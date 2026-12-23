"""Commands for the advisories API."""

import re
from typing import Optional

import click

from ecosystems_cli.commands.decorators import common_options, override_auto_command
from ecosystems_cli.commands.execution import execute_api_call, update_context
from ecosystems_cli.commands.generator import APICommandGenerator
from ecosystems_cli.helpers.build_kwargs import build_kwargs
from ecosystems_cli.helpers.purl_parser import apply_purl

advisories = APICommandGenerator.create_api_group("advisories")


class Sha256Digest(click.ParamType):
    """A SHA-256 hex digest, lowercased.

    The patch route only matches ``^[0-9a-f]{64}$`` (the spec's pattern): an
    uppercase or malformed digest got an HTML 404, reported as "not found"
    even for a patch that exists.
    """

    name = "sha256"

    def convert(self, value, param, ctx):
        digest = str(value).strip().lower()
        if not re.fullmatch(r"[0-9a-f]{64}", digest):
            self.fail(f"{value!r} is not a SHA-256 digest (64 hexadecimal characters).", param, ctx)
        return digest


for _param in advisories.commands["get_patch"].params:
    if _param.name == "sha256":
        _param.type = Sha256Digest()


@override_auto_command(advisories, "get_advisories", help="list advisories")
@click.option(
    "--purl",
    type=str,
    default=None,
    help="Package URL (PURL). Example: pkg:npm/fsa. A version (pkg:npm/fsa@1.0.0) sets --version.",
)
@click.option("--ecosystem", type=str, default=None, help="Ecosystem to filter by")
@click.option("--package-name", type=str, default=None, help="Package to filter by")
@click.option("--severity", type=str, default=None, help="Severity to filter by")
@click.option(
    "--version",
    type=str,
    default=None,
    help="Only advisories whose affected ranges match this version. Requires ecosystem and package name.",
)
@click.option("--repository-url", type=str, default=None, help="Repository URL to filter by")
@click.option("--page", type=click.IntRange(min=1), default=None, help="pagination page number")
@click.option("--per-page", type=click.IntRange(min=1), default=None, help="Number of records to return")
@click.option("--created-after", type=str, default=None, help="filter by created_at after given time")
@click.option("--updated-after", type=str, default=None, help="filter by updated_at after given time")
@click.option("--sort", type=str, default=None, help="Comma-separated columns to sort by (default: published_at)")
@click.option("--order", type=str, default=None, help="Comma-separated asc/desc per sort column (default: desc)")
@click.option("--source", type=str, default=None, help="Source to filter by (e.g. github, erlef, cpansa, osv)")
@common_options
@click.pass_context
def get_advisories(
    ctx,
    timeout: int,
    format: str,
    domain: Optional[str],
    mailto: Optional[str],
    purl: Optional[str],
    ecosystem: Optional[str],
    package_name: Optional[str],
    severity: Optional[str],
    version: Optional[str],
    repository_url: Optional[str],
    page: Optional[int],
    per_page: Optional[int],
    created_after: Optional[str],
    updated_after: Optional[str],
    sort: Optional[str],
    order: Optional[str],
    source: Optional[str] = None,
):
    """List advisories with optional PURL support.

    Args:
        ctx: Click context
        timeout: Request timeout
        format: Output format
        domain: API domain
        mailto: Email for polite pool access
        purl: Package URL (alternative to ecosystem + package_name)
        ecosystem: Ecosystem to filter by
        package_name: Package name to filter by
        severity: Severity to filter by
        version: Only advisories whose affected ranges match this version
        repository_url: Repository URL to filter by
        page: Pagination page number
        per_page: Number of records to return
        created_after: Filter by created_at after given time
        updated_after: Filter by updated_at after given time
        sort: Field to order results by
        order: Direction to order results by
    """
    update_context(ctx, timeout, format, domain, mailto)

    # Explicit flags win over PURL-derived values.
    parsed = apply_purl(purl, with_version=True)
    ecosystem = ecosystem or parsed.get("ecosystem")
    package_name = package_name or parsed.get("package_name")
    version = version or parsed.get("version")

    # The API rejects a version filter without a package (HTTP 400); fail fast.
    if version and not (ecosystem and package_name):
        raise click.UsageError("--version requires --ecosystem and --package-name (or a --purl).")

    # Build kwargs for the API call
    kwargs = build_kwargs(
        ecosystem=ecosystem,
        package_name=package_name,
        severity=severity,
        version=version,
        repository_url=repository_url,
        page=page,
        per_page=per_page,
        created_after=created_after,
        updated_after=updated_after,
        sort=sort,
        order=order,
        source=source,
    )

    execute_api_call(ctx, "advisories", operation_id="getAdvisories", call_args=(), call_kwargs=kwargs)


@override_auto_command(
    advisories,
    "lookup_advisories",
    help=(
        "lookup advisories by Package URL (PURL), repository URL or CPE. One is required; "
        "when several are given, the API uses the first of purl, repository URL, CPE."
    ),
)
@click.option("--purl", type=str, default=None, help="Package URL (PURL). Example: pkg:npm/lodash@4.17.20")
@click.option("--repository-url", type=str, default=None, help="Source repository URL. Example: https://github.com/rails/rails")
@click.option(
    "--cpe",
    type=str,
    default=None,
    help="CPE 2.3 name with a vendor and product; * in the version field matches all versions. "
    "Example: cpe:2.3:a:argoproj:argo_workflows:4.0.6:*:*:*:*:go:*:*",
)
@common_options
@click.pass_context
def lookup_advisories(
    ctx,
    timeout: int,
    format: str,
    domain: Optional[str],
    mailto: Optional[str],
    purl: Optional[str],
    repository_url: Optional[str],
    cpe: Optional[str],
):
    """Lookup advisories by PURL, repository URL or CPE.

    The API requires one of purl/repository_url/cpe; validate locally so the
    mistake is a usage error instead of a doomed network round-trip.
    """
    update_context(ctx, timeout, format, domain, mailto)

    if not (purl or repository_url or cpe):
        raise click.UsageError("One of --purl, --repository-url or --cpe is required.")

    kwargs = build_kwargs(purl=purl, repository_url=repository_url, cpe=cpe)
    execute_api_call(ctx, "advisories", operation_id="lookupAdvisories", call_args=(), call_kwargs=kwargs)
