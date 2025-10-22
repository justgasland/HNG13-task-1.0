# # analyzer/views.py
# import json
# from urllib.parse import unquote
# from django.http import JsonResponse
# from django.views.decorators.csrf import csrf_exempt
# from django.utils.decorators import method_decorator
# from django.views import View

# from .models import (
#     get_string_by_value,
#     get_all_strings,
#     create_string,
#     delete_string_by_value,
# )
# from .utils import parse_natural_language


# @method_decorator(csrf_exempt, name='dispatch')
# class CreateStringView(View):
#     def post(self, request):
#         try:
#             data = json.loads(request.body)
#         except json.JSONDecodeError:
#             return JsonResponse({"detail": "Invalid JSON"}, status=400)

#         if "value" not in data:
#             return JsonResponse({"detail": "Missing 'value' field"}, status=400)

#         value = data["value"]
#         if not isinstance(value, str):
#             return JsonResponse({"detail": "'value' must be a string"}, status=422)

#         existing = get_string_by_value(value)
#         if existing:
#             return JsonResponse({"detail": "String already exists"}, status=409)

#         obj = create_string(value)
#         return JsonResponse(obj, status=201)


# class GetStringView(View):
#     def get(self, request, encoded_value):
#         value = unquote(encoded_value)
#         obj = get_string_by_value(value)
#         if not obj:
#             return JsonResponse({"detail": "String not found"}, status=404)
#         return JsonResponse(obj)


# class ListStringsView(View):
#     def get(self, request):
#         # Parse query params
#         is_palindrome = request.GET.get('is_palindrome')
#         min_length = request.GET.get('min_length')
#         max_length = request.GET.get('max_length')
#         word_count = request.GET.get('word_count')
#         contains_char = request.GET.get('contains_character')

#         # Validate and convert
#         filters_applied = {}

#         try:
#             if is_palindrome is not None:
#                 is_palindrome = is_palindrome.lower() == 'true'
#                 filters_applied['is_palindrome'] = is_palindrome

#             if min_length is not None:
#                 min_length = int(min_length)
#                 filters_applied['min_length'] = min_length

#             if max_length is not None:
#                 max_length = int(max_length)
#                 filters_applied['max_length'] = max_length

#             if word_count is not None:
#                 word_count = int(word_count)
#                 filters_applied['word_count'] = word_count

#             if contains_char is not None:
#                 if len(contains_char) != 1:
#                     return JsonResponse({"detail": "'contains_character' must be a single character"}, status=400)
#                 filters_applied['contains_character'] = contains_char

#         except ValueError:
#             return JsonResponse({"detail": "Invalid query parameter type"}, status=400)

#         # Filter
#         all_items = get_all_strings()
#         filtered = []

#         for item in all_items:
#             p = item['properties']
#             match = True

#             if 'is_palindrome' in filters_applied and p['is_palindrome'] != filters_applied['is_palindrome']:
#                 match = False
#             if 'min_length' in filters_applied and p['length'] < filters_applied['min_length']:
#                 match = False
#             if 'max_length' in filters_applied and p['length'] > filters_applied['max_length']:
#                 match = False
#             if 'word_count' in filters_applied and p['word_count'] != filters_applied['word_count']:
#                 match = False
#             if 'contains_character' in filters_applied and filters_applied['contains_character'] not in item['value']:
#                 match = False

#             if match:
#                 filtered.append(item)

#         return JsonResponse({
#             "data": filtered,
#             "count": len(filtered),
#             "filters_applied": filters_applied,
#         })


# class NaturalLanguageFilterView(View):
#     def get(self, request):
#         query = request.GET.get('query', '').strip()
#         if not query:
#             return JsonResponse({"detail": "Missing 'query' parameter"}, status=400)

#         try:
#             parsed_filters = parse_natural_language(query)
#         except ValueError:
#             return JsonResponse({"detail": "Unable to parse natural language query"}, status=400)

#         # Reuse filtering logic
#         all_items = get_all_strings()
#         filtered = []

#         for item in all_items:
#             p = item['properties']
#             match = True

#             if 'is_palindrome' in parsed_filters and p['is_palindrome'] != parsed_filters['is_palindrome']:
#                 match = False
#             if 'min_length' in parsed_filters and p['length'] < parsed_filters['min_length']:
#                 match = False
#             if 'word_count' in parsed_filters and p['word_count'] != parsed_filters['word_count']:
#                 match = False
#             if 'contains_character' in parsed_filters and parsed_filters['contains_character'] not in item['value']:
#                 match = False

#             if match:
#                 filtered.append(item)

#         return JsonResponse({
#             "data": filtered,
#             "count": len(filtered),
#             "interpreted_query": {
#                 "original": query,
#                 "parsed_filters": parsed_filters,
#             }
#         })


# @method_decorator(csrf_exempt, name='dispatch')
# class DeleteStringView(View):
#     def delete(self, request, encoded_value):
#         value = unquote(encoded_value)
#         success = delete_string_by_value(value)
#         if not success:
#             return JsonResponse({"detail": "String not found"}, status=404)
#         return JsonResponse({}, status=204)

# analyzer/views.py
import json
from urllib.parse import unquote
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View

from .models import (
    get_string_by_value,
    get_all_strings,
    create_string,
    delete_string_by_value,
)
from .utils import parse_natural_language


@method_decorator(csrf_exempt, name='dispatch')
class StringsView(View):
    """
    Handles:
      POST /strings/   → create
      GET  /strings/   → list with filters
    """

    def post(self, request):
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"detail": "Invalid JSON"}, status=400)

        if "value" not in data:
            return JsonResponse({"detail": "Missing 'value' field"}, status=400)

        value = data["value"]
        if not isinstance(value, str):
            return JsonResponse({"detail": "'value' must be a string"}, status=422)

        if get_string_by_value(value):
            return JsonResponse({"detail": "String already exists"}, status=409)

        obj = create_string(value)
        return JsonResponse(obj, status=201)

    def get(self, request):
        # Parse query parameters
        is_palindrome = request.GET.get('is_palindrome')
        min_length = request.GET.get('min_length')
        max_length = request.GET.get('max_length')
        word_count = request.GET.get('word_count')
        contains_char = request.GET.get('contains_character')

        filters_applied = {}

        # Validate and convert parameters
        try:
            if is_palindrome is not None:
                if is_palindrome.lower() not in ('true', 'false'):
                    return JsonResponse({"detail": "'is_palindrome' must be 'true' or 'false'"}, status=400)
                filters_applied['is_palindrome'] = is_palindrome.lower() == 'true'

            if min_length is not None:
                filters_applied['min_length'] = int(min_length)

            if max_length is not None:
                filters_applied['max_length'] = int(max_length)

            if word_count is not None:
                filters_applied['word_count'] = int(word_count)

            if contains_char is not None:
                if len(contains_char) != 1:
                    return JsonResponse({"detail": "'contains_character' must be a single character"}, status=400)
                filters_applied['contains_character'] = contains_char

        except ValueError:
            return JsonResponse({"detail": "Invalid query parameter type"}, status=400)

        # Apply filters
        all_items = get_all_strings()
        filtered = []

        for item in all_items:
            p = item['properties']
            match = True

            if 'is_palindrome' in filters_applied and p['is_palindrome'] != filters_applied['is_palindrome']:
                match = False
            if 'min_length' in filters_applied and p['length'] < filters_applied['min_length']:
                match = False
            if 'max_length' in filters_applied and p['length'] > filters_applied['max_length']:
                match = False
            if 'word_count' in filters_applied and p['word_count'] != filters_applied['word_count']:
                match = False
            if 'contains_character' in filters_applied and filters_applied['contains_character'] not in item['value']:
                match = False

            if match:
                filtered.append(item)

        return JsonResponse({
            "data": filtered,
            "count": len(filtered),
            "filters_applied": filters_applied,
        })


@method_decorator(csrf_exempt, name='dispatch')
class StringDetailView(View):
    """Handles GET and DELETE for /strings/<value>/"""
    
    def get(self, request, encoded_value):
        value = unquote(encoded_value)
        obj = get_string_by_value(value)
        if not obj:
            return JsonResponse({"detail": "String not found"}, status=404)
        return JsonResponse(obj)

    def delete(self, request, encoded_value):
        value = unquote(encoded_value)
        if delete_string_by_value(value):
            return JsonResponse({}, status=204)
        return JsonResponse({"detail": "String not found"}, status=404)


class NaturalLanguageFilterView(View):
    def get(self, request):
        query = request.GET.get('query', '').strip()
        if not query:
            return JsonResponse({"detail": "Missing 'query' parameter"}, status=400)

        try:
            parsed_filters = parse_natural_language(query)
        except ValueError:
            return JsonResponse({"detail": "Unable to parse natural language query"}, status=400)

        all_items = get_all_strings()
        filtered = []

        for item in all_items:
            p = item['properties']
            match = True

            if 'is_palindrome' in parsed_filters and p['is_palindrome'] != parsed_filters['is_palindrome']:
                match = False
            if 'min_length' in parsed_filters and p['length'] < parsed_filters['min_length']:
                match = False
            if 'word_count' in parsed_filters and p['word_count'] != parsed_filters['word_count']:
                match = False
            if 'contains_character' in parsed_filters and parsed_filters['contains_character'] not in item['value']:
                match = False

            if match:
                filtered.append(item)

        return JsonResponse({
            "data": filtered,
            "count": len(filtered),
            "interpreted_query": {
                "original": query,
                "parsed_filters": parsed_filters,
            }
        })