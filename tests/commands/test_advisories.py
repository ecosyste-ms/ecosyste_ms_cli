"""Tests for the advisories commands."""

from unittest import mock

from click.testing import CliRunner


class TestAdvisoriesCommands:
    """Test cases for advisories commands."""

    def setup_method(self):
        """Set up test dependencies."""
        self.runner = CliRunner()
        # Import the advisories group to ensure commands are registered
        from ecosystems_cli.commands.advisories import advisories

        self.advisories_group = advisories

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_advisories_packages(self, mock_print_output, mock_api_factory):
        """Test getting packages that have advisories."""
        mock_api_factory.call.return_value = [
            {"ecosystem": "npm", "package_name": "lodash"},
            {"ecosystem": "pypi", "package_name": "django"},
        ]

        result = self.runner.invoke(self.advisories_group, ["get_advisories_packages"], obj={"timeout": 20, "format": "table"})

        assert result.exit_code == 0
        # get_client call removed - now using api_factory.call
        mock_api_factory.call.assert_called_once_with(
            "advisories",
            "getAdvisoriesPackages",
            path_params={},
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_advisories(self, mock_print_output, mock_api_factory):
        """Test searching advisories with filters."""
        mock_api_factory.call.return_value = [{"uuid": "123", "title": "Test Advisory", "severity": "high"}]

        result = self.runner.invoke(
            self.advisories_group,
            ["get_advisories", "--ecosystem", "npm", "--severity", "high", "--page", "1", "--per-page", "10"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "advisories",
            "getAdvisories",
            path_params={},
            query_params={
                "ecosystem": "npm",
                "severity": "high",
                "page": 1,
                "per_page": 10,
            },
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_advisory(self, mock_print_output, mock_api_factory):
        """Test getting a specific advisory by UUID."""
        mock_api_factory.call.return_value = {
            "uuid": "test-uuid-123",
            "title": "Security Advisory",
            "severity": "critical",
            "cvss_score": 9.8,
        }

        result = self.runner.invoke(
            self.advisories_group, ["get_advisory", "test-uuid-123"], obj={"timeout": 20, "format": "json"}
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "advisories",
            "getAdvisory",
            path_params={"advisoryUUID": "test-uuid-123"},
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_error")
    def test_get_advisory_error(self, mock_print_error, mock_api_factory):
        """Test error handling when getting an advisory."""
        mock_api_factory.call.side_effect = Exception("Advisory not found")

        result = self.runner.invoke(self.advisories_group, ["get_advisory", "nonexistent-uuid"], obj={"timeout": 20})

        assert result.exit_code == 1
        mock_print_error.assert_called_once_with("Unexpected error: Advisory not found", console=mock.ANY)

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    def test_api_error_goes_to_stderr_not_stdout(self, mock_api_factory):
        """Error panels are diagnostics: stderr only, so piped stdout stays clean."""
        from ecosystems_cli.exceptions import APINotFoundError

        mock_api_factory.call.side_effect = APINotFoundError('Not found: {"error":"not found"}')

        result = self.runner.invoke(
            self.advisories_group,
            ["get_advisory", "nonexistent-uuid"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 1
        assert "Error" not in result.stdout
        assert "not found" in result.stderr

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_lookup_advisories_by_purl(self, mock_print_output, mock_api_factory):
        """Test looking up advisories by Package URL (PURL)."""
        mock_api_factory.call.return_value = [
            {
                "uuid": "adv-123",
                "title": "Lodash Prototype Pollution",
                "severity": "high",
                "cvss_score": 7.4,
                "packages": [
                    {
                        "ecosystem": "npm",
                        "package_name": "lodash",
                        "purl": "pkg:npm/lodash",
                        "affected_versions": ["< 4.17.21"],
                        "unaffected_versions": [">= 4.17.21"],
                    }
                ],
            }
        ]

        result = self.runner.invoke(
            self.advisories_group,
            ["lookup_advisories", "--purl", "pkg:npm/lodash@4.17.20"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "advisories",
            "lookupAdvisories",
            path_params={},
            query_params={"purl": "pkg:npm/lodash@4.17.20"},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_lookup_advisories_by_repository_url(self, mock_print_output, mock_api_factory):
        """Test looking up advisories by source repository URL."""
        mock_api_factory.call.return_value = [{"uuid": "adv-456", "title": "Rails Advisory", "severity": "critical"}]

        result = self.runner.invoke(
            self.advisories_group,
            ["lookup_advisories", "--repository-url", "https://github.com/rails/rails"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "advisories",
            "lookupAdvisories",
            path_params={},
            query_params={"repository_url": "https://github.com/rails/rails"},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_error")
    def test_lookup_advisories_by_purl_invalid(self, mock_print_error, mock_api_factory):
        """Test error handling for invalid PURL in lookup."""
        mock_api_factory.call.side_effect = Exception("Invalid PURL format")

        result = self.runner.invoke(self.advisories_group, ["lookup_advisories", "--purl", "invalid-purl"], obj={"timeout": 20})

        assert result.exit_code == 1
        mock_print_error.assert_called_once_with("Unexpected error: Invalid PURL format", console=mock.ANY)

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_advisories_with_purl(self, mock_print_output, mock_api_factory):
        """Test get_advisories with PURL parameter."""
        mock_api_factory.call.return_value = [{"uuid": "123", "title": "Test Advisory", "severity": "high"}]

        result = self.runner.invoke(
            self.advisories_group,
            ["get_advisories", "--purl", "pkg:npm/fsa", "--severity", "high"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "advisories",
            "getAdvisories",
            path_params={},
            query_params={
                "ecosystem": "npm",
                "package_name": "fsa",
                "severity": "high",
            },
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_advisories_with_scoped_purl(self, mock_print_output, mock_api_factory):
        """Test get_advisories with scoped package PURL."""
        mock_api_factory.call.return_value = [{"uuid": "456", "title": "Babel Advisory", "severity": "critical"}]

        result = self.runner.invoke(
            self.advisories_group,
            ["get_advisories", "--purl", "pkg:npm/@babel/traverse"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "advisories",
            "getAdvisories",
            path_params={},
            query_params={
                "ecosystem": "npm",
                "package_name": "@babel/traverse",
            },
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_advisories_explicit_flags_override_purl(self, mock_print_output, mock_api_factory):
        """Test that explicit --ecosystem/--package-name win over PURL-derived values."""
        mock_api_factory.call.return_value = [{"uuid": "789", "title": "Override Test", "severity": "low"}]

        result = self.runner.invoke(
            self.advisories_group,
            ["get_advisories", "--purl", "pkg:npm/fsa", "--ecosystem", "pypi", "--package-name", "django"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "advisories",
            "getAdvisories",
            path_params={},
            query_params={
                "ecosystem": "pypi",
                "package_name": "django",
            },
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_advisories_with_version(self, mock_print_output, mock_api_factory):
        """Test that --version is sent as the version filter."""
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.advisories_group,
            ["get_advisories", "--ecosystem", "npm", "--package-name", "lodash", "--version", "4.17.20"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "advisories",
            "getAdvisories",
            path_params={},
            query_params={"ecosystem": "npm", "package_name": "lodash", "version": "4.17.20"},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_advisories_versioned_purl_sets_version(self, mock_print_output, mock_api_factory):
        """Test that a PURL's version becomes the version filter."""
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.advisories_group,
            ["get_advisories", "--purl", "pkg:npm/lodash@4.17.20"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "advisories",
            "getAdvisories",
            path_params={},
            query_params={"ecosystem": "npm", "package_name": "lodash", "version": "4.17.20"},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_advisories_explicit_version_overrides_purl(self, mock_print_output, mock_api_factory):
        """Test that an explicit --version wins over the PURL's version."""
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.advisories_group,
            ["get_advisories", "--purl", "pkg:npm/lodash@4.17.20", "--version", "4.17.21"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "advisories",
            "getAdvisories",
            path_params={},
            query_params={"ecosystem": "npm", "package_name": "lodash", "version": "4.17.21"},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    def test_get_advisories_version_requires_package(self, mock_api_factory):
        """Test that --version without ecosystem and package name is a usage error."""
        result = self.runner.invoke(
            self.advisories_group,
            ["get_advisories", "--ecosystem", "npm", "--version", "4.17.20"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 2
        assert "--version requires" in result.output
        mock_api_factory.call.assert_not_called()

    def test_get_advisories_invalid_purl_raises(self):
        """Test that an unparseable --purl raises a UsageError."""
        result = self.runner.invoke(
            self.advisories_group,
            ["get_advisories", "--purl", "not-a-purl"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code != 0
        assert "Invalid PURL" in result.output

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_sources(self, mock_print_output, mock_api_factory):
        """Test listing advisory sources."""
        mock_api_factory.call.return_value = [
            {"id": 1, "name": "GitHub", "kind": "github", "advisories_count": 5000},
            {"id": 2, "name": "Erlef", "kind": "erlef", "advisories_count": 100},
        ]

        result = self.runner.invoke(
            self.advisories_group,
            ["get_sources"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "advisories",
            "getSources",
            path_params={},
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_source(self, mock_print_output, mock_api_factory):
        """Test getting a specific advisory source by kind."""
        mock_api_factory.call.return_value = {
            "id": 1,
            "name": "GitHub",
            "kind": "github",
            "url": "https://github.com/advisories",
            "advisories_count": 5000,
        }

        result = self.runner.invoke(
            self.advisories_group,
            ["get_source", "github"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "advisories",
            "getSource",
            path_params={"sourceKind": "github"},
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_advisories_with_source_filter(self, mock_print_output, mock_api_factory):
        """Test filtering advisories by source."""
        mock_api_factory.call.return_value = [{"uuid": "abc", "title": "Test", "severity": "medium"}]

        result = self.runner.invoke(
            self.advisories_group,
            ["get_advisories", "--source", "github"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "advisories",
            "getAdvisories",
            path_params={},
            query_params={"source": "github"},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()


class TestLookupAdvisoriesValidation:
    """One of --purl/--repository-url/--cpe is required, validated locally."""

    def setup_method(self):
        self.runner = CliRunner()
        from ecosystems_cli.commands.advisories import advisories

        self.advisories_group = advisories

    def test_no_lookup_option_is_usage_error(self):
        result = self.runner.invoke(self.advisories_group, ["lookup_advisories"], obj={"timeout": 20, "format": "json"})

        assert result.exit_code == 2
        assert "One of --purl, --repository-url or --cpe is required." in result.output + result.stderr

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_cpe_alone_is_enough(self, mock_print_output, mock_api_factory):
        mock_api_factory.call.return_value = []
        cpe = "cpe:2.3:a:argoproj:argo_workflows:4.0.6:*:*:*:*:go:*:*"

        result = self.runner.invoke(
            self.advisories_group,
            ["lookup_advisories", "--cpe", cpe],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0, result.output
        assert mock_api_factory.call.call_args.kwargs["query_params"] == {"cpe": cpe}

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_both_purl_and_repository_url_forwarded(self, mock_print_output, mock_api_factory):
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.advisories_group,
            ["lookup_advisories", "--purl", "pkg:npm/lodash", "--repository-url", "https://github.com/x/y"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        query = mock_api_factory.call.call_args.kwargs["query_params"]
        assert query == {"purl": "pkg:npm/lodash", "repository_url": "https://github.com/x/y"}


class TestAdvisoriesPatchAndDownstreamCommands:
    """Operations added with the downstream patches API."""

    def setup_method(self):
        self.runner = CliRunner()
        from ecosystems_cli.commands.advisories import advisories

        self.advisories_group = advisories

    def _invoke(self, args):
        return self.runner.invoke(self.advisories_group, args, obj={"timeout": 20, "format": "json"})

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_patches_passes_filters_as_query_params(self, mock_print_output, mock_api_factory):
        mock_api_factory.call.return_value = []

        result = self._invoke(["get_patches", "--purl", "pkg:cargo/h2", "--distribution", "debian", "--per-page", "10"])

        assert result.exit_code == 0, result.output
        mock_api_factory.call.assert_called_once_with(
            "advisories",
            "getPatches",
            path_params={},
            query_params={"purl": "pkg:cargo/h2", "distribution": "debian", "per_page": 10},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_patch_maps_sha256_to_path(self, mock_print_output, mock_api_factory):
        mock_api_factory.call.return_value = {}
        sha256 = "a" * 64

        result = self._invoke(["get_patch", sha256])

        assert result.exit_code == 0, result.output
        assert mock_api_factory.call.call_args.args == ("advisories", "getPatch")
        assert mock_api_factory.call.call_args.kwargs["path_params"] == {"sha256": sha256}
        assert mock_api_factory.call.call_args.kwargs["query_params"] == {}

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_advisory_related_packages_maps_uuid_to_path(self, mock_print_output, mock_api_factory):
        mock_api_factory.call.return_value = []

        result = self._invoke(["get_advisory_related_packages", "some-uuid"])

        assert result.exit_code == 0, result.output
        assert mock_api_factory.call.call_args.args == ("advisories", "getAdvisoryRelatedPackages")
        assert mock_api_factory.call.call_args.kwargs["path_params"] == {"advisoryUUID": "some-uuid"}

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_advisory_downstream_releases_maps_uuid_and_paging(self, mock_print_output, mock_api_factory):
        mock_api_factory.call.return_value = []

        result = self._invoke(["get_advisory_downstream_releases", "some-uuid", "--page", "2"])

        assert result.exit_code == 0, result.output
        assert mock_api_factory.call.call_args.args == ("advisories", "getAdvisoryDownstreamReleases")
        assert mock_api_factory.call.call_args.kwargs["path_params"] == {"advisoryUUID": "some-uuid"}
        assert mock_api_factory.call.call_args.kwargs["query_params"] == {"page": 2}

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    def test_get_patches_rejects_a_distribution_outside_the_spec_enum(self, mock_api_factory):
        """The API answers an unknown distribution with an empty list, which looks like "no patches"."""
        result = self._invoke(["get_patches", "--distribution", "debain"])

        assert result.exit_code == 2
        assert "'debain' is not one of 'debian', 'homebrew', 'ubuntu'" in result.output
        mock_api_factory.call.assert_not_called()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_patches_distribution_ignores_case(self, mock_print_output, mock_api_factory):
        mock_api_factory.call.return_value = []

        result = self._invoke(["get_patches", "--distribution", "Debian"])

        assert result.exit_code == 0, result.output
        assert mock_api_factory.call.call_args.kwargs["query_params"] == {"distribution": "debian"}

    def test_get_patches_help_lists_distributions(self):
        result = self._invoke(["get_patches", "--help"])
        assert "[debian|homebrew|ubuntu]" in result.output

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_patch_lowercases_the_digest(self, mock_print_output, mock_api_factory):
        """The API only routes lowercase hex; an uppercase digest came back as an HTML 404."""
        mock_api_factory.call.return_value = {}

        result = self._invoke(["get_patch", "AB" * 32])

        assert result.exit_code == 0, result.output
        assert mock_api_factory.call.call_args.kwargs["path_params"] == {"sha256": "ab" * 32}

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    def test_get_patch_rejects_a_malformed_digest(self, mock_api_factory):
        result = self._invoke(["get_patch", "abc123"])

        assert result.exit_code == 2
        assert "64 hexadecimal characters" in result.output
        mock_api_factory.call.assert_not_called()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_commands_tell_print_output_their_operation(self, mock_print_output, mock_api_factory):
        mock_api_factory.call.return_value = []

        self._invoke(["get_advisory_downstream_releases", "some-uuid"])

        assert mock_print_output.call_args.kwargs["operation_id"] == "getAdvisoryDownstreamReleases"
