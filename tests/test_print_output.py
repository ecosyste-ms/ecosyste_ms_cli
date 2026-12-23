from rich.console import Console

from ecosystems_cli.helpers.print_output import (
    TableFieldSelector,
    _format_json,
    _format_jsonl,
    _format_table,
    _format_tsv,
    _select_table_fields,
    print_output,
)


def test_format_json_with_dict():
    """Test that _format_json returns proper JSON syntax for dict data."""
    from io import StringIO

    data = {"foo": "bar", "baz": 1}
    console = Console(file=StringIO(), force_terminal=True, color_system=None, width=80)
    _format_json(data, console)

    # This test will fail initially since _format_json doesn't exist yet


def test_format_tsv_with_list():
    """Test that _format_tsv properly formats list data as TSV."""
    from io import StringIO

    data = [{"foo": "bar", "baz": 1}, {"foo": "qux", "baz": 2}]
    output = StringIO()
    console = Console(file=output, force_terminal=True, color_system=None, width=80)
    _format_tsv(data, console)

    # This test will fail initially since _format_tsv doesn't exist yet


def test_format_jsonl_with_list():
    """Test that _format_jsonl properly formats list data as JSONL."""
    from io import StringIO

    data = [{"foo": "bar"}, {"foo": "baz"}]
    output = StringIO()
    console = Console(file=output, force_terminal=True, color_system=None, width=80)
    _format_jsonl(data, console)

    # This test will fail initially since _format_jsonl doesn't exist yet


def test_print_output_json(capsys):
    data = {"foo": "bar", "baz": 1}
    console = Console(file=None, force_terminal=True, color_system=None, width=80)
    print_output(data, format_type="json", console=console)
    # No assertion: just ensure no exceptions and output is printed


def test_print_output_tsv(capsys):
    data = [{"foo": "bar", "baz": 1}, {"foo": "qux", "baz": 2}]
    console = Console(file=None, force_terminal=True, color_system=None, width=80)
    print_output(data, format_type="tsv", console=console)


def test_print_output_jsonl(capsys):
    data = [{"foo": "bar"}, {"foo": "baz"}]
    console = Console(file=None, force_terminal=True, color_system=None, width=80)
    print_output(data, format_type="jsonl", console=console)


def test_jsonl_long_records_not_wrapped(capsys):
    """Each JSONL record must stay on one physical line so piped output stays valid."""
    import json

    data = [{"description": "x" * 500, "id": 1}, {"description": "y" * 500, "id": 2}]
    print_output(data, format_type="jsonl", console=Console(width=80))

    lines = [line for line in capsys.readouterr().out.splitlines() if line.strip()]
    assert len(lines) == 2
    for line in lines:
        json.loads(line)  # raises if a record was split across lines


def test_tsv_long_rows_not_wrapped(capsys):
    """TSV header and rows must not be wrapped when piped (Console width 80)."""
    data = [{"name": "a" * 300, "id": 1}, {"name": "b" * 300, "id": 2}]
    print_output(data, format_type="tsv", console=Console(width=80))

    lines = [line for line in capsys.readouterr().out.splitlines() if line.strip()]
    assert len(lines) == 3  # header + 2 rows, none wrapped
    assert lines[0].split("\t") == ["name", "id"]


def test_format_tsv_with_scalar_list(capsys):
    """A list of scalars (e.g. package names) renders one value per line, not a crash."""
    data = ["react-dom", "react-router-dom"]
    print_output(data, format_type="tsv", console=Console(width=80))

    lines = [line for line in capsys.readouterr().out.splitlines() if line.strip()]
    assert lines == ["value", "react-dom", "react-router-dom"]


def test_tsv_escapes_embedded_newlines_and_tabs(capsys):
    """Embedded newlines/tabs in values must not fragment records across lines.

    Every record occupies exactly one physical line with the same column
    count as the header; control characters are escaped as \\n, \\t, \\r.
    """
    data = [
        {"name": "pkg-a", "description": "line one\nline two\ttabbed\rcarriage"},
        {"name": "pkg-b", "description": "plain"},
    ]
    print_output(data, format_type="tsv", console=Console(width=80))

    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 3  # header + 2 records, nothing fragmented
    assert all(len(line.split("\t")) == 2 for line in lines)
    assert lines[1] == "pkg-a\tline one\\nline two\\ttabbed\\rcarriage"


def test_tsv_escapes_backslashes_unambiguously(capsys):
    """A literal backslash-n in data must stay distinguishable from an escaped newline."""
    data = [{"name": "pkg", "description": "literal \\n backslash"}]
    print_output(data, format_type="tsv", console=Console(width=80))

    lines = capsys.readouterr().out.splitlines()
    # The pre-existing backslash doubles, so consumers can round-trip:
    # "\\n" (escaped backslash + n) vs "\n" (escaped newline).
    assert lines[1] == "pkg\tliteral \\\\n backslash"


def test_tsv_escapes_values_nested_in_dicts(capsys):
    """Newlines inside nested structures (rendered by format_value) are escaped too."""
    data = [{"name": "pkg", "meta": {"note": "a\nb"}}]
    print_output(data, format_type="tsv", console=Console(width=80))

    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 2
    assert "\\n" in lines[1]


def test_tsv_renders_null_and_booleans_as_tsv_conventions(capsys):
    """None becomes an empty cell and booleans lowercase true/false, not Python literals."""
    data = [{"name": "pkg", "repository_url": None, "has_sbom": False, "active": True}]
    print_output(data, format_type="tsv", console=Console(width=80))

    lines = capsys.readouterr().out.splitlines()
    assert lines[1] == "pkg\t\tfalse\ttrue"


def test_tsv_single_object_renders_null_and_booleans_as_tsv_conventions(capsys):
    """The flattened single-object path uses the same cell conventions as list rows."""
    data = {"name": "pkg", "repository_url": None, "has_sbom": False}
    print_output(data, format_type="tsv", console=Console(width=80))

    lines = capsys.readouterr().out.splitlines()
    assert lines[1] == "pkg\t\tfalse"


def test_tsv_empty_list_emits_nothing(capsys):
    """An empty result set must not fabricate a 'value'/'[]' row."""
    print_output([], format_type="tsv", console=Console(width=80))

    assert capsys.readouterr().out == ""


def test_table_empty_list_prints_no_results(capsys):
    """An empty result set in table format says 'No results' instead of bare '[]'."""
    from io import StringIO

    output = StringIO()
    console = Console(file=output, force_terminal=True, color_system=None, width=80)
    print_output([], format_type="table", console=console)

    out = output.getvalue()
    assert "No results" in out
    assert "[]" not in out


def test_format_table_with_scalar_list(capsys):
    """A list of scalars renders a single Value column rather than raising AttributeError."""
    data = ["react-dom", "react-router-dom"]
    print_output(data, format_type="table", console=Console(width=120))

    out = capsys.readouterr().out
    assert "Value" in out
    assert "react-dom" in out
    assert "react-router-dom" in out


def test_format_table_with_scalar_list_does_not_raise():
    """Direct _format_table call on a scalar list must not raise."""
    from io import StringIO

    console = Console(file=StringIO(), force_terminal=True, color_system=None, width=80)
    _format_table([1, 2, 3], console)


def test_select_table_fields_with_common_fields():
    """Test that _select_table_fields selects appropriate fields."""
    data = [{"id": 1, "name": "foo", "extra": "data"}, {"id": 2, "name": "bar", "extra": "more"}]
    headers = list(data[0].keys())

    selected = _select_table_fields(headers)

    # Should prioritize common fields like id and name
    assert "id" in selected
    assert "name" in selected
    # This test will fail initially since _select_table_fields doesn't exist yet


def test_select_table_fields_uses_given_api_priorities():
    """The calling API's priorities win over guessing from overlapping field names."""
    headers = ["id", "url", "language", "keywords"]

    assert _select_table_fields(headers, api_name="awesome") == ["url", "language"]


def test_select_table_fields_falls_back_to_detection_without_overlap():
    headers = ["id", "name", "extra"]

    assert _select_table_fields(headers, api_name="resolve") == _select_table_fields(headers)


def test_format_table_with_list():
    """Test that _format_table properly formats list data as table."""
    from io import StringIO

    data = [{"id": 1, "name": "foo"}, {"id": 2, "name": "bar"}]
    output = StringIO()
    console = Console(file=output, force_terminal=True, color_system=None, width=80)
    _format_table(data, console)

    # This test will fail initially since _format_table doesn't exist yet


def test_print_output_table(capsys):
    data = [{"id": 1, "name": "foo"}, {"id": 2, "name": "bar"}]
    console = Console(file=None, force_terminal=True, color_system=None, width=80)
    print_output(data, format_type="table", console=console)


class TestTableFieldSelector:
    """Test the TableFieldSelector class."""

    def test_init(self):
        """Test TableFieldSelector initialization."""
        priority_fields = {"repos": ["full_name", "name"]}
        selector = TableFieldSelector(priority_fields, max_selected_fields=3)

        assert selector.max_selected_fields == 3
        assert "repos" in selector.priority_fields
        assert "common" in selector.priority_fields
        assert selector.priority_fields["common"] == ["id", "name", "title"]

    def test_detect_api_type_with_matching_fields(self):
        """Test API type detection when fields match."""
        priority_fields = {"repos": ["full_name", "stars"], "packages": ["platform", "downloads"]}
        selector = TableFieldSelector(priority_fields)

        # Test repos detection
        headers = ["full_name", "description", "language"]
        assert selector._detect_api_type(headers) == "repos"

        # Test packages detection
        headers = ["name", "platform", "version"]
        assert selector._detect_api_type(headers) == "packages"

    def test_detect_api_type_defaults_to_common(self):
        """Test API type detection defaults to common."""
        priority_fields = {"repos": ["full_name", "stars"]}
        selector = TableFieldSelector(priority_fields)

        headers = ["id", "name", "description"]
        assert selector._detect_api_type(headers) == "common"

    def test_select_fields_api_specific(self):
        """Test field selection for API-specific fields."""
        priority_fields = {
            "repos": ["full_name", "stars", "language"],
        }
        selector = TableFieldSelector(priority_fields, max_selected_fields=2)

        headers = ["full_name", "stars", "language", "description"]
        selected = selector.select_fields(headers)

        assert len(selected) == 2
        assert "full_name" in selected
        assert "stars" in selected

    def test_select_fields_falls_back_to_common(self):
        """Test field selection falls back to common fields."""
        priority_fields = {"repos": ["not_present", "also_not_present"]}
        selector = TableFieldSelector(priority_fields, max_selected_fields=2)

        headers = ["id", "name", "description"]
        selected = selector.select_fields(headers)

        assert len(selected) == 2
        assert "id" in selected
        assert "name" in selected

    def test_select_fields_uses_remaining_headers(self):
        """Test field selection uses remaining headers when needed."""
        priority_fields = {}
        selector = TableFieldSelector(priority_fields, max_selected_fields=2)

        headers = ["custom1", "custom2", "custom3"]
        selected = selector.select_fields(headers)

        assert len(selected) == 2
        assert "custom1" in selected
        assert "custom2" in selected

    def test_ensure_minimum_fields(self):
        """Test ensuring minimum of 2 fields."""
        priority_fields = {"repos": ["full_name"]}
        selector = TableFieldSelector(priority_fields, max_selected_fields=2)

        headers = ["full_name", "other_field"]
        selected = selector.select_fields(headers)

        assert len(selected) == 2
        assert "full_name" in selected
        assert "other_field" in selected

    def test_no_duplicate_fields(self):
        """Test that fields are not duplicated."""
        priority_fields = {"repos": ["name"], "common": ["name", "id"]}
        selector = TableFieldSelector(priority_fields, max_selected_fields=3)

        headers = ["name", "id", "description"]
        selected = selector.select_fields(headers)

        assert len(selected) == len(set(selected))  # No duplicates
        assert "name" in selected
        assert "id" in selected

    def test_empty_headers(self):
        """Test behavior with empty headers."""
        priority_fields = {"repos": ["full_name"]}
        selector = TableFieldSelector(priority_fields)

        selected = selector.select_fields([])
        assert selected == []

    def test_select_table_fields_uses_selector(self):
        """Test that _select_table_fields uses TableFieldSelector."""
        headers = ["full_name", "stars", "language", "description"]
        selected = _select_table_fields(headers)

        assert isinstance(selected, list)
        assert len(selected) >= 1
        assert len(selected) <= 2


def test_table_long_values_fold_instead_of_truncate():
    """A job location URL must stay fully readable — an ellipsis destroys the id."""
    from io import StringIO

    url = "https://sbom.ecosyste.ms/api/v1/jobs/c3be4371-4c9a-49da-a3f9-9aaaaaaaaaaa"
    output = StringIO()
    console = Console(file=output, force_terminal=True, color_system=None, width=60)
    print_output({"id": "c3be4371", "location": url}, format_type="table", console=console)

    out = output.getvalue()
    assert "…" not in out
    # The full uuid tail survives (possibly split across folded lines).
    assert "9aaaaaaaaaaa" in out.replace("\n", "").replace(" ", "").replace("│", "")


def test_json_utc_datetime_serializes_with_z_suffix(capsys):
    """UTC timestamps keep a timezone designator in JSON output ('Z', not naive)."""
    from datetime import datetime, timezone

    data = {"created_at": datetime(2022, 4, 4, 15, 19, 23, 81000, tzinfo=timezone.utc)}
    print_output(data, format_type="json", console=Console(width=80))

    out = capsys.readouterr().out
    assert '"2022-04-04T15:19:23.081000Z"' in out


SEARCH_RESPONSE = {
    "total": 2,
    "results": [{"name": "httpie", "ecosystem": "pypi"}, {"name": "http-prompt", "ecosystem": "pypi"}],
    "facets": {"ecosystems": {"pypi": 2}},
}


def test_tsv_renders_rows_of_a_results_envelope(capsys):
    """A {"total", "results", "facets"} response is tabulated by its results, one row each."""
    print_output(SEARCH_RESPONSE, format_type="tsv")
    assert capsys.readouterr().out.splitlines() == ["name\tecosystem", "httpie\tpypi", "http-prompt\tpypi"]


def test_table_renders_rows_of_a_results_envelope():
    from io import StringIO

    output = StringIO()
    print_output(SEARCH_RESPONSE, format_type="table", console=Console(file=output, width=120), api_name="packages")
    text = output.getvalue()
    # One row per result under the result's own columns, not a Field/Value table of the envelope.
    assert "Name" in text and "Field" not in text
    assert "httpie" in text and "http-prompt" in text


def test_json_formats_keep_the_whole_results_envelope(capsys):
    import json

    print_output(SEARCH_RESPONSE, format_type="json")
    assert json.loads(capsys.readouterr().out) == SEARCH_RESPONSE
    print_output(SEARCH_RESPONSE, format_type="jsonl")
    assert json.loads(capsys.readouterr().out) == SEARCH_RESPONSE


def test_a_record_with_other_list_fields_is_not_unwrapped(capsys):
    """Only a "results" list is an envelope; a package's maintainers list is part of the record."""
    print_output({"name": "express", "maintainers": [{"login": "a"}]}, format_type="tsv")
    assert capsys.readouterr().out.splitlines()[0].split("\t")[0] == "name"


DOWNSTREAM_RELEASES = [
    {"distribution": "debian", "package_name": "rust-h2", "version": "0.4.7-3", "upstream_version": "0.4.7", "affected": False},
    {
        "distribution": "ubuntu",
        "package_name": "rust-h2",
        "version": "0.3.24-1",
        "upstream_version": "0.3.24",
        "affected": True,
    },
]


def _table_text(data, **kwargs):
    from io import StringIO

    output = StringIO()
    print_output(data, format_type="table", console=Console(file=output, width=160), **kwargs)
    return output.getvalue()


def test_downstream_releases_table_shows_version_and_affected():
    """Two columns (distribution, package) made the releases indistinguishable and hid the answer."""
    text = _table_text(DOWNSTREAM_RELEASES, api_name="advisories", operation_id="getAdvisoryDownstreamReleases")
    header = next(line for line in text.splitlines() if "Distribution" in line)
    for column in ("Distribution", "Package_name", "Version", "Upstream_version", "Affected"):
        assert column in header
    assert "0.3.24-1" in text and "True" in text


def test_other_operations_keep_the_two_column_default():
    text = _table_text(DOWNSTREAM_RELEASES, api_name="advisories", operation_id="getAdvisories")
    header = next(line for line in text.splitlines() if "Distribution" in line)
    assert "Affected" not in header
