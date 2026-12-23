"""Shared utilities for building Click parameter decorators from OpenAPI parameters."""

from typing import Dict, List, Tuple

import click

INT64_MAX = 2**63 - 1


class NonEmptyString(click.ParamType):
    """A string option that rejects empty or whitespace-only values."""

    name = "text"

    def convert(self, value, param, ctx):
        if not str(value).strip():
            self.fail("must not be empty", param, ctx)
        return value


NON_EMPTY_STRING = NonEmptyString()

# Query parameters whose spec enum is not the whole story: the packages API
# sorts by columns beyond its documented list (e.g. ``id``) and by comma-separated
# lists of them, so ``sort`` stays free text rather than becoming a Choice.
FREE_TEXT_ENUM_PARAMS = frozenset({"sort"})

# A boolean option takes an optional value: a bare ``--compact`` means true,
# and ``--compact true``/``--compact false`` keep working.
OPTIONAL_BOOL = {"type": bool, "is_flag": False, "flag_value": True, "metavar": "[BOOLEAN]"}


def build_body_decorators(request_body: dict) -> Tuple[List, List[str]]:
    """Build click option decorators for an operation's JSON request body.

    Auto-generated commands map path/query parameters from ``parameters``; this
    covers the other input channel -- a ``requestBody`` -- by turning each
    top-level property of its ``application/json`` schema into a ``--option``.
    Array properties become repeatable (``multiple=True``) options; a required
    array needs at least one value.

    Returns the decorators plus the list of body property names, so the caller
    can separate body fields from path/query kwargs when invoking the API
    (otherwise they would be misclassified as query parameters).

    Bodies described only by a ``$ref`` (no inline ``properties``) yield no
    options; such operations simply expose no body fields.
    """
    schema = request_body.get("content", {}).get("application/json", {}).get("schema", {})
    properties = schema.get("properties", {})
    required = set(schema.get("required", []))

    decorators = []
    body_params = []
    for prop_name, prop_schema in properties.items():
        body_params.append(prop_name)
        option_name = prop_name.replace("_", "-")
        prop_type = prop_schema.get("type", "string")
        description = prop_schema.get("description", "")

        if prop_type == "array":
            decorators.append(
                click.option(
                    f"--{option_name}",
                    prop_name,
                    multiple=True,
                    help=description,
                    required=prop_name in required,
                )
            )
        else:
            type_kwargs = {"type": int} if prop_type == "integer" else {"type": None}
            if prop_type == "boolean":
                type_kwargs = OPTIONAL_BOOL
            decorators.append(
                click.option(
                    f"--{option_name}",
                    prop_name,
                    help=description,
                    required=prop_name in required,
                    **type_kwargs,
                )
            )

    return decorators, body_params


def _array_option_name(param_name: str) -> str:
    """Option name for an array query parameter: Rails-style ``name[]`` drops the brackets."""
    return param_name[:-2] if param_name.endswith("[]") else param_name


def array_query_params(parameters: List[dict]) -> Dict[str, str]:
    """Map each array query parameter's Click keyword argument to its spec name.

    ``build_click_decorators`` turns an array query parameter such as
    ``keywords[]`` into a repeatable ``--keywords`` option, whose values arrive
    as a tuple under ``keywords``. Callers use this map to send them as a list
    under the spec name, which ``requests`` repeats (``keywords[]=a&keywords[]=b``).
    """
    return {
        _array_option_name(p["name"]).replace("-", "_"): p["name"]
        for p in parameters
        if p.get("in") == "query" and p.get("schema", {}).get("type") == "array"
    }


def build_click_decorators(parameters: List[dict]) -> List:
    """Build click decorators from OpenAPI parameters.

    This utility function converts OpenAPI parameter definitions into Click
    decorators for command-line arguments and options.

    Args:
        parameters: List of OpenAPI parameter definitions

    Returns:
        List of Click parameter decorators
    """
    click_decorators = []
    for param in parameters:
        param_name = param.get("name")
        param_in = param.get("in")
        param_description = param.get("description", "")
        param_required = param.get("required", False)
        param_schema = param.get("schema", {})
        param_type = param_schema.get("type", "string")

        python_param_name = param_name.replace("_", "-")

        if param_in == "path":
            click_decorators.append(click.argument(param_name))
        elif param_in == "query" and param_type == "array":
            # A repeatable option; "keywords[]" becomes --keywords. The values
            # go back under the spec name via array_query_params().
            name = _array_option_name(param_name)
            click_decorators.append(
                click.option(
                    f"--{name.replace('_', '-')}",
                    name.replace("-", "_"),
                    multiple=True,
                    type=NON_EMPTY_STRING,
                    help=param_description,
                    required=param_required,
                )
            )
        elif param_in == "query":
            click_type = None
            if param_type == "integer":
                # Pagination values are forwarded to the API verbatim, where
                # zero/negative values and values beyond int64 produce opaque
                # 500s; validate them client-side.
                if param_name in ("page", "per_page"):
                    click_type = click.IntRange(min=1, max=INT64_MAX)
                else:
                    click_type = int
            elif param_type == "string" and param_schema.get("enum") and param_name not in FREE_TEXT_ENUM_PARAMS:
                # Off-list values are often ignored upstream, so a typo looks like
                # an empty result. Case-insensitive; the spec's spelling is sent.
                click_type = click.Choice(param_schema["enum"], case_sensitive=False)
            elif param_type == "string":
                # An empty value is sent as "param=" and silently ignored upstream.
                click_type = NON_EMPTY_STRING

            type_kwargs = OPTIONAL_BOOL if param_type == "boolean" else {"type": click_type}
            option_decorator = click.option(
                f"--{python_param_name}",
                param_name.replace("-", "_"),
                help=param_description,
                required=param_required,
                **type_kwargs,
            )
            click_decorators.append(option_decorator)

    return click_decorators
