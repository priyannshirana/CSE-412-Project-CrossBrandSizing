import json
import os
import time

from google import genai
from google.genai import types

import db_queries

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
FALLBACK_MODEL_NAME = os.getenv("GEMINI_FALLBACK_MODEL", "")
MAX_TOOL_ROUNDS = 3
MAX_BUSY_RETRIES = 3
GENDER = "Men"

SYSTEM_PROMPT = """You are NoGuess, a clothing size assistant.
Only answer from the tool results, never make up measurements or sizes.
Our database has these brands: H&M, Zara, UNIQLO, Levi's, Gap, adidas. Categories: Tops, Bottoms. All charts are men's.
Measurements are in inches. If the user doesn't say a category, assume Tops.
Convert words to size labels before calling a tool: small -> S, medium -> M, large -> L, extra large -> XL.
If a tool returns an error, tell the user in one friendly sentence and suggest what we do have.
Keep answers short: the recommended size first, then one sentence on why (the measurements), then a fit tip if there is one."""


def clean_text(text):
    cleaned = ""
    for ch in str(text).lower().replace(" and ", ""):
        if ch.isalnum():
            cleaned = cleaned + ch
    return cleaned


def resolve_brand(brand_text):
    wanted = clean_text(brand_text)
    all_brands = db_queries.list_brands()
    for brand in all_brands:
        if clean_text(brand["brand_name"]) == wanted:
            return brand
    return None


def brand_names():
    names = []
    for brand in db_queries.list_brands():
        names.append(brand["brand_name"])
    return names


def resolve_category(category_text):
    text = str(category_text).strip().lower()
    if text in ["top", "tops", "shirt", "shirts", "tshirt", "t-shirt", "tee"]:
        return "Tops"
    if text in ["bottom", "bottoms", "pants", "jeans", "trousers", "shorts"]:
        return "Bottoms"
    return None


def clean_size(size_text):
    text = str(size_text).strip().upper()
    word_to_label = {
        "EXTRA SMALL": "XS",
        "XSMALL": "XS",
        "SMALL": "S",
        "MEDIUM": "M",
        "MED": "M",
        "LARGE": "L",
        "EXTRA LARGE": "XL",
        "XLARGE": "XL",
        "XX LARGE": "XXL",
        "XXLARGE": "XXL",
        "2XL": "XXL",
    }
    if text in word_to_label:
        return word_to_label[text]
    return text


def range_text(low, high):
    if low is None and high is None:
        return "-"
    if low is None:
        low = high
    if high is None:
        high = low
    if low == high:
        return str(low) + " in"
    return str(low) + "-" + str(high) + " in"


def measurement_row(measurements):
    row = {
        "brand": measurements["brand_name"],
        "size": measurements["size_label"],
        "chest": range_text(measurements.get("chest_min"), measurements.get("chest_max")),
        "waist": range_text(measurements.get("waist_min"), measurements.get("waist_max")),
    }
    return row


def unknown_brand_error(brand_text):
    return {"error": "We don't have the brand '" + str(brand_text) + "'.", "brands_we_have": brand_names()}


def unknown_category_error(category_text):
    return {"error": "Unknown category '" + str(category_text) + "'. We have Tops and Bottoms."}


def find_equivalent_size(brand_a, size, brand_b, category):
    found_a = resolve_brand(brand_a)
    found_b = resolve_brand(brand_b)
    category_name = resolve_category(category)
    if found_a is None:
        return unknown_brand_error(brand_a)
    if found_b is None:
        return unknown_brand_error(brand_b)
    if category_name is None:
        return unknown_category_error(category)

    size_label = clean_size(size)
    converted = db_queries.convert_size(found_a["brand_name"], size_label, found_b["brand_name"], category_name, GENDER)
    if not converted["ok"]:
        return {"error": converted["message"]}

    rows = []
    if converted["source_measurements"] is not None:
        rows.append(measurement_row(converted["source_measurements"]))
    if converted["target_measurements"] is not None:
        rows.append(measurement_row(converted["target_measurements"]))

    size_up_label = None
    fit_tendency = found_b["fit_tendency"]
    if fit_tendency is not None and "small" in fit_tendency.lower():
        target_charts = db_queries.get_size_charts(brand_name=found_b["brand_name"], category_name=category_name, gender_or_fit=GENDER)
        for index in range(len(target_charts)):
            if target_charts[index]["size_label"] == converted["recommended_size"] and index + 1 < len(target_charts):
                size_up_label = target_charts[index + 1]["size_label"]
        if size_up_label is not None:
            size_up_measurements = db_queries.get_chest_waist_measurements(found_b["brand_name"], size_up_label, category_name, GENDER)
            if size_up_measurements is not None:
                rows.append(measurement_row(size_up_measurements))

    result = {
        "brand_a": found_a["brand_name"],
        "size_a": size_label,
        "brand_b": found_b["brand_name"],
        "category": category_name,
        "best_size": converted["recommended_size"],
        "brand_b_fit_tendency": fit_tendency,
        "size_up_option": size_up_label,
        "difference_in": converted["measurement_delta"],
        "rows": rows,
        "log": {
            "source_brand": found_a["brand_name"],
            "target_brand": found_b["brand_name"],
            "category_name": category_name,
            "size_label": converted["recommended_size"],
            "result_summary": converted["message"],
        },
    }
    return result


def brands_that_run_small(category=None):
    category_name = None
    if category is not None and str(category).strip() != "":
        category_name = resolve_category(category)
        if category_name is None:
            return unknown_category_error(category)

    small_review_counts = {}
    reviews = db_queries.get_fit_reviews(category_name=category_name)
    for review in reviews:
        rating = review["fit_rating"]
        if rating is not None and "small" in rating.lower():
            brand_name = review["brand_name"]
            if brand_name not in small_review_counts:
                small_review_counts[brand_name] = 0
            small_review_counts[brand_name] = small_review_counts[brand_name] + 1

    rows = []
    for brand in db_queries.get_brand_fit_tendencies():
        brand_name = brand["brand_name"]
        fit_tendency = brand["fit_tendency"]
        marked_small = fit_tendency is not None and "small" in fit_tendency.lower()
        review_count = 0
        if brand_name in small_review_counts:
            review_count = small_review_counts[brand_name]
        if marked_small or review_count > 0:
            rows.append({"brand": brand_name, "fit_tendency": fit_tendency, "runs_small_reviews": review_count})

    category_text = category_name
    if category_text is None:
        category_text = "all categories"

    return {
        "category": category_text,
        "rows": rows,
        "tip": "size up one if you want a relaxed fit",
        "log": {"category_name": category_name, "result_summary": str(len(rows)) + " brand(s) run small"},
    }


def get_size_chart(brand, category):
    found_brand = resolve_brand(brand)
    category_name = resolve_category(category)
    if found_brand is None:
        return unknown_brand_error(brand)
    if category_name is None:
        return unknown_category_error(category)

    charts = db_queries.get_size_charts(brand_name=found_brand["brand_name"], category_name=category_name, gender_or_fit=GENDER)
    if len(charts) == 0:
        return {"error": "No " + category_name + " size chart for " + found_brand["brand_name"] + " yet."}

    rows = []
    for chart in charts:
        measurements = db_queries.get_chest_waist_measurements(found_brand["brand_name"], chart["size_label"], category_name, GENDER)
        if measurements is not None:
            row = measurement_row(measurements)
            del row["brand"]
            if category_name == "Bottoms":
                del row["chest"]
            rows.append(row)

    reviews = []
    for review in db_queries.get_fit_reviews(brand_name=found_brand["brand_name"], category_name=category_name):
        reviews.append(review["review_text"])

    return {
        "brand": found_brand["brand_name"],
        "category": category_name,
        "fit_tag": found_brand["fit_tendency"],
        "rows": rows,
        "reviews": reviews,
        "log": {
            "target_brand": found_brand["brand_name"],
            "category_name": category_name,
            "result_summary": found_brand["brand_name"] + " " + category_name + " size chart",
        },
    }


def compare_measurement(measurement_type, size, category="Tops"):
    category_name = resolve_category(category)
    if category_name is None:
        return unknown_category_error(category)
    measurement_name = str(measurement_type).strip().lower()
    if measurement_name not in ["chest", "waist"]:
        return {"error": "We can compare Chest or Waist."}

    size_label = clean_size(size)
    compared = db_queries.compare_measurements_across_brands(size_label, category_name, GENDER)

    rows = []
    for item in compared:
        low = item.get(measurement_name + "_min")
        high = item.get(measurement_name + "_max")
        if low is None and high is None:
            continue
        rows.append({"brand": item["brand_name"], measurement_name: range_text(low, high)})

    if len(rows) == 0:
        return {"error": "No brand has " + measurement_name + " for size " + size_label + " in " + category_name + "."}

    return {
        "measurement": measurement_name,
        "size": size_label,
        "category": category_name,
        "rows": rows,
        "log": {
            "category_name": category_name,
            "size_label": size_label,
            "result_summary": "compared " + measurement_name + " for size " + size_label + " across " + str(len(rows)) + " brands",
        },
    }


def get_fit_reviews(brand, category=None):
    found_brand = resolve_brand(brand)
    if found_brand is None:
        return unknown_brand_error(brand)
    category_name = None
    if category is not None and str(category).strip() != "":
        category_name = resolve_category(category)

    reviews = db_queries.get_fit_reviews(brand_name=found_brand["brand_name"], category_name=category_name)
    rows = []
    for review in reviews:
        rows.append({
            "size": review["size_label"],
            "fit": review["fit_rating"],
            "review": review["review_text"],
        })

    return {
        "brand": found_brand["brand_name"],
        "fit_tendency": found_brand["fit_tendency"],
        "rows": rows,
        "log": {
            "target_brand": found_brand["brand_name"],
            "category_name": category_name,
            "result_summary": str(len(rows)) + " fit review(s)",
        },
    }


find_equivalent_size_declaration = {
    "name": "find_equivalent_size",
    "description": "Find the size at brand_b that matches the user's size at brand_a, using size chart measurements. Use for questions like 'I'm a M at Uniqlo, what should I get at Zara?'",
    "parameters": {
        "type": "object",
        "properties": {
            "brand_a": {"type": "string", "description": "Brand the user already knows their size in, e.g. UNIQLO"},
            "size": {"type": "string", "description": "User's size at brand_a, e.g. M, L, XS, or a waist number like 32"},
            "brand_b": {"type": "string", "description": "Brand the user wants to buy from, e.g. Zara"},
            "category": {"type": "string", "enum": ["Tops", "Bottoms"]},
        },
        "required": ["brand_a", "size", "brand_b", "category"],
    },
}

brands_that_run_small_declaration = {
    "name": "brands_that_run_small",
    "description": "List the brands that run small (users should size up), optionally only for one category.",
    "parameters": {
        "type": "object",
        "properties": {
            "category": {"type": "string", "enum": ["Tops", "Bottoms"]},
        },
    },
}

get_size_chart_declaration = {
    "name": "get_size_chart",
    "description": "Get the full size chart for one brand and category, e.g. 'Show me Zara tops'.",
    "parameters": {
        "type": "object",
        "properties": {
            "brand": {"type": "string"},
            "category": {"type": "string", "enum": ["Tops", "Bottoms"]},
        },
        "required": ["brand", "category"],
    },
}

compare_measurement_declaration = {
    "name": "compare_measurement",
    "description": "Compare one measurement (chest or waist) for the same size across every brand, e.g. 'Compare chest for size M'.",
    "parameters": {
        "type": "object",
        "properties": {
            "measurement_type": {"type": "string", "enum": ["chest", "waist"]},
            "size": {"type": "string", "description": "Size label like M or 32"},
            "category": {"type": "string", "enum": ["Tops", "Bottoms"]},
        },
        "required": ["measurement_type", "size"],
    },
}

get_fit_reviews_declaration = {
    "name": "get_fit_reviews",
    "description": "Get fit reviews people left for a brand, e.g. 'What do people say about Zara?'",
    "parameters": {
        "type": "object",
        "properties": {
            "brand": {"type": "string"},
            "category": {"type": "string", "enum": ["Tops", "Bottoms"]},
        },
        "required": ["brand"],
    },
}

ALL_DECLARATIONS = [
    find_equivalent_size_declaration,
    brands_that_run_small_declaration,
    get_size_chart_declaration,
    compare_measurement_declaration,
    get_fit_reviews_declaration,
]

TOOL_FUNCTIONS = {
    "find_equivalent_size": find_equivalent_size,
    "brands_that_run_small": brands_that_run_small,
    "get_size_chart": get_size_chart,
    "compare_measurement": compare_measurement,
    "get_fit_reviews": get_fit_reviews,
}


def run_tool(tool_name, tool_args):
    if tool_name not in TOOL_FUNCTIONS:
        return {"error": "unknown tool " + tool_name}
    function_to_call = TOOL_FUNCTIONS[tool_name]
    try:
        result = function_to_call(**tool_args)
    except Exception as e:
        print("tool", tool_name, "crashed:", e)
        result = {"error": "Something went wrong looking that up."}
    return result


def log_tool_call(question, user_key, result):
    log_fields = {}
    if isinstance(result, dict) and "log" in result:
        log_fields = result["log"]
    summary = log_fields.get("result_summary")
    if isinstance(result, dict) and "error" in result:
        summary = result["error"]
    try:
        db_queries.save_search_history(
            query_text=question,
            user_key=user_key,
            source_brand=log_fields.get("source_brand"),
            target_brand=log_fields.get("target_brand"),
            category_name=log_fields.get("category_name"),
            size_label=log_fields.get("size_label"),
            gender_or_fit=GENDER,
            result_summary=summary,
        )
    except Exception as e:
        print("save_search_history failed:", e)


def make_json_safe(value):
    return json.loads(json.dumps(value, default=str))


def build_contents(question, history):
    contents = []
    if history is not None:
        for message in history:
            role = "user"
            if message["role"] == "assistant":
                role = "model"
            contents.append(types.Content(role=role, parts=[types.Part(text=message["content"])]))
    contents.append(types.Content(role="user", parts=[types.Part(text=question)]))
    return contents


def is_busy_error(error_text):
    return "503" in error_text or "UNAVAILABLE" in error_text


def generate_with_retry(client, contents, config):
    models_to_try = [MODEL_NAME]
    if FALLBACK_MODEL_NAME != "" and FALLBACK_MODEL_NAME != MODEL_NAME:
        models_to_try.append(FALLBACK_MODEL_NAME)

    last_error = None
    for model_name in models_to_try:
        wait_seconds = 1
        for attempt in range(MAX_BUSY_RETRIES):
            try:
                return client.models.generate_content(model=model_name, contents=contents, config=config)
            except Exception as e:
                if not is_busy_error(str(e)):
                    raise
                last_error = e
                print("gemini busy on", model_name, "attempt", attempt + 1, "of", MAX_BUSY_RETRIES)
                if attempt + 1 < MAX_BUSY_RETRIES:
                    time.sleep(wait_seconds)
                    wait_seconds = wait_seconds * 2
    raise last_error


def ask(question, user_key=None, history=None):
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key is None or api_key == "":
        return {"answer": "GEMINI_API_KEY is missing, add it to .env", "rows": [], "tool_used": None}

    client = genai.Client(api_key=api_key)
    gemini_tools = types.Tool(function_declarations=ALL_DECLARATIONS)
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        tools=[gemini_tools],
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
    )

    contents = build_contents(question, history)
    tool_used = None
    rows_to_show = []

    try:
        for round_number in range(MAX_TOOL_ROUNDS):
            response = generate_with_retry(client, contents, config)

            model_content = response.candidates[0].content
            function_calls = []
            if model_content is not None and model_content.parts is not None:
                for part in model_content.parts:
                    if part.function_call is not None:
                        function_calls.append(part.function_call)

            if len(function_calls) == 0:
                answer_text = response.text
                if answer_text is None or answer_text.strip() == "":
                    answer_text = "Sorry, I couldn't come up with an answer for that."
                return {"answer": answer_text, "rows": rows_to_show, "tool_used": tool_used}

            contents.append(model_content)
            response_parts = []
            for call in function_calls:
                tool_args = {}
                if call.args is not None:
                    tool_args = dict(call.args)

                result = run_tool(call.name, tool_args)
                log_tool_call(question, user_key, result)
                tool_used = call.name

                if isinstance(result, dict) and "rows" in result:
                    rows_to_show = result["rows"]

                result_for_model = make_json_safe(result)
                if isinstance(result_for_model, dict) and "log" in result_for_model:
                    del result_for_model["log"]

                function_response = types.FunctionResponse(name=call.name, response={"result": result_for_model}, id=call.id)
                response_parts.append(types.Part(function_response=function_response))

            contents.append(types.Content(role="user", parts=response_parts))

        return {"answer": "That question needed too many lookups, try asking it more simply.", "rows": rows_to_show, "tool_used": tool_used}

    except Exception as e:
        print("gemini error:", e)
        error_text = str(e)
        if "429" in error_text or "RESOURCE_EXHAUSTED" in error_text:
            return {"answer": "Too many questions at once (free tier limit), wait a few seconds and try again.", "rows": [], "tool_used": tool_used}
        if is_busy_error(error_text):
            return {"answer": "The AI is busy right now (high demand), try again in a minute.", "rows": [], "tool_used": tool_used}
        return {"answer": "Couldn't reach the AI right now, try again in a bit.", "rows": [], "tool_used": tool_used}


if __name__ == "__main__":
    test_questions = [
        "I'm a medium at Uniqlo, what should I get at Zara?",
        "Which brands run small in tops?",
        "I wear a 32 waist at Levi's, what size at Gap?",
    ]
    for q in test_questions:
        print("Q:", q)
        out = ask(q)
        print("tool:", out["tool_used"])
        print("A:", out["answer"])
        print("rows:", out["rows"])
        print("-" * 40)
