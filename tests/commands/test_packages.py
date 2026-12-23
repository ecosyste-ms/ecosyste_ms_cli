"""Tests for the packages commands."""

from unittest import mock

from click.testing import CliRunner


class TestPackagesCommands:
    """Test cases for packages commands."""

    def setup_method(self):
        """Set up test dependencies."""
        self.runner = CliRunner()
        # Import the packages group to ensure commands are registered
        from ecosystems_cli.commands.packages import packages

        self.packages_group = packages

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_lookup_package(self, mock_print_output, mock_api_factory):
        """Test looking up a package by name and ecosystem."""
        mock_api_factory.call.return_value = [
            {
                "ecosystem": "npm",
                "name": "react",
                "latest_version": "18.2.0",
                "description": "React is a JavaScript library for building user interfaces.",
            }
        ]

        result = self.runner.invoke(
            self.packages_group,
            ["lookup_package", "--ecosystem", "npm", "--name", "react"],
            obj={"timeout": 20, "format": "table"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "lookupPackage",
            path_params={},
            query_params={
                "ecosystem": "npm",
                "name": "react",
            },
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_lookup_package_by_purl(self, mock_print_output, mock_api_factory):
        """Test looking up a package by purl."""
        mock_api_factory.call.return_value = [
            {
                "ecosystem": "pypi",
                "name": "django",
                "latest_version": "4.2.0",
                "repository_url": "https://github.com/django/django",
            }
        ]

        result = self.runner.invoke(
            self.packages_group,
            ["lookup_package", "--purl", "pkg:pypi/django"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "lookupPackage",
            path_params={},
            query_params={
                "purl": "pkg:pypi/django",
            },
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_keywords(self, mock_print_output, mock_api_factory):
        """Test getting keywords."""
        mock_api_factory.call.return_value = [
            {"name": "javascript", "packages_count": 1000},
            {"name": "react", "packages_count": 500},
        ]

        result = self.runner.invoke(
            self.packages_group,
            ["get_keywords", "--page", "1", "--per-page", "20"],
            obj={"timeout": 20, "format": "table"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getKeywords",
            path_params={},
            query_params={
                "page": 1,
                "per_page": 20,
            },
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_keyword(self, mock_print_output, mock_api_factory):
        """Test getting a specific keyword."""
        mock_api_factory.call.return_value = {
            "name": "typescript",
            "packages_count": 300,
            "packages": [
                {"ecosystem": "npm", "name": "@types/node"},
                {"ecosystem": "npm", "name": "@types/react"},
            ],
        }

        result = self.runner.invoke(
            self.packages_group,
            ["get_keyword", "typescript"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getKeyword",
            path_params={"keywordName": "typescript"},
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_registries(self, mock_print_output, mock_api_factory):
        """Test getting registries."""
        mock_api_factory.call.return_value = [
            {"name": "npmjs.org", "ecosystem": "npm", "packages_count": 2000000},
            {"name": "pypi.org", "ecosystem": "pypi", "packages_count": 400000},
        ]

        result = self.runner.invoke(
            self.packages_group,
            ["get_registries"],
            obj={"timeout": 20, "format": "table"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getRegistries",
            path_params={},
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_error")
    def test_lookup_package_error(self, mock_print_error, mock_api_factory):
        """Test error handling when looking up a package."""
        mock_api_factory.call.side_effect = Exception("Package not found")

        result = self.runner.invoke(
            self.packages_group,
            ["lookup_package", "--ecosystem", "npm", "--name", "nonexistent"],
            obj={"timeout": 20},
        )

        assert result.exit_code == 1
        mock_print_error.assert_called_once_with("Unexpected error: Package not found", console=mock.ANY)

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_registry_package_with_args(self, mock_print_output, mock_api_factory):
        """Test getting a package by registry name and package name (positional args)."""
        mock_api_factory.call.return_value = {
            "ecosystem": "npm",
            "name": "lodash",
            "latest_version": "4.17.21",
            "description": "Lodash modular utilities.",
        }

        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package", "npm", "lodash"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getRegistryPackage",
            path_params={
                "registryName": "npm",
                "packageName": "lodash",
            },
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_registry_package_with_purl(self, mock_print_output, mock_api_factory):
        """Test getting a package by PURL."""
        mock_api_factory.call.return_value = {
            "ecosystem": "npm",
            "name": "lodash",
            "latest_version": "4.17.21",
            "description": "Lodash modular utilities.",
        }

        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package", "--purl", "pkg:npm/lodash"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getRegistryPackage",
            path_params={
                "registryName": "npmjs.org",
                "packageName": "lodash",
            },
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_registry_package_with_scoped_purl(self, mock_print_output, mock_api_factory):
        """Test getting a package by scoped PURL (e.g., @types/node)."""
        mock_api_factory.call.return_value = {
            "ecosystem": "npm",
            "name": "@types/node",
            "latest_version": "20.0.0",
            "description": "TypeScript definitions for Node.js",
        }

        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package", "--purl", "pkg:npm/@types/node"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getRegistryPackage",
            path_params={
                "registryName": "npmjs.org",
                "packageName": "@types/node",
            },
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_registry_package_positional_overrides_purl(self, mock_print_output, mock_api_factory):
        """Test that explicit positional args win over PURL-derived values."""
        mock_api_factory.call.return_value = {"ecosystem": "pypi", "name": "django"}

        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package", "--purl", "pkg:npm/lodash", "pypi.org", "django"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getRegistryPackage",
            path_params={"registryName": "pypi.org", "packageName": "django"},
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    def test_get_registry_package_invalid_purl_raises(self):
        """Test that an unparseable --purl raises a UsageError."""
        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package", "--purl", "not-a-purl"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code != 0
        assert "Invalid PURL" in result.output

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_registry_package_version_with_args(self, mock_print_output, mock_api_factory):
        """Test getting a package version by registry, name, and version (positional args)."""
        mock_api_factory.call.return_value = {
            "ecosystem": "npm",
            "name": "lodash",
            "version": "4.17.21",
            "published_at": "2021-02-20T10:00:00Z",
        }

        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package_version", "npm", "lodash", "4.17.21"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getRegistryPackageVersion",
            path_params={
                "registryName": "npm",
                "packageName": "lodash",
                "versionNumber": "4.17.21",
            },
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_registry_package_version_with_purl(self, mock_print_output, mock_api_factory):
        """Test getting a package version by PURL."""
        mock_api_factory.call.return_value = {
            "ecosystem": "npm",
            "name": "lodash",
            "version": "4.17.21",
            "published_at": "2021-02-20T10:00:00Z",
        }

        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package_version", "--purl", "pkg:npm/lodash@4.17.21"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getRegistryPackageVersion",
            path_params={
                "registryName": "npmjs.org",
                "packageName": "lodash",
                "versionNumber": "4.17.21",
            },
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_registry_package_version_with_scoped_purl(self, mock_print_output, mock_api_factory):
        """Test getting a package version by scoped PURL."""
        mock_api_factory.call.return_value = {
            "ecosystem": "npm",
            "name": "@babel/core",
            "version": "7.22.0",
            "published_at": "2023-05-26T10:00:00Z",
        }

        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package_version", "--purl", "pkg:npm/@babel/core@7.22.0"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getRegistryPackageVersion",
            path_params={
                "registryName": "npmjs.org",
                "packageName": "@babel/core",
                "versionNumber": "7.22.0",
            },
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    def test_get_registry_package_missing_args(self):
        """Test error when no arguments or PURL provided."""
        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code != 0
        assert "Either --purl or both REGISTRY_NAME and PACKAGE_NAME arguments are required" in result.output

    def test_get_registry_package_version_missing_args(self):
        """Test error when insufficient arguments provided for version command."""
        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package_version", "npm", "lodash"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code != 0
        assert "Either --purl (with version) or all three arguments" in result.output

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_registry_package_version_positional_overrides_purl(self, mock_print_output, mock_api_factory):
        """Test explicit positional args (including version) win over PURL-derived values."""
        mock_api_factory.call.return_value = {"ecosystem": "pypi", "name": "django", "version": "5.0.0"}

        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package_version", "--purl", "pkg:npm/lodash@4.17.21", "pypi.org", "django", "5.0.0"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getRegistryPackageVersion",
            path_params={"registryName": "pypi.org", "packageName": "django", "versionNumber": "5.0.0"},
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    def test_get_registry_package_version_invalid_purl_raises(self):
        """Test that an unparseable --purl raises a UsageError."""
        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package_version", "--purl", "not-a-purl"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code != 0
        assert "Invalid PURL" in result.output

    def test_get_registry_package_version_purl_without_version(self):
        """Test error when PURL is provided without version."""
        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package_version", "--purl", "pkg:npm/lodash"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code != 0
        assert "Either --purl (with version) or all three arguments" in result.output

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_critical_packages(self, mock_print_output, mock_api_factory):
        """Test getting critical packages."""
        mock_api_factory.call.return_value = [
            {
                "ecosystem": "npm",
                "name": "lodash",
                "critical": True,
                "dependent_packages_count": 100000,
            },
            {
                "ecosystem": "npm",
                "name": "react",
                "critical": True,
                "dependent_packages_count": 80000,
            },
        ]

        result = self.runner.invoke(
            self.packages_group,
            ["get_critical_packages", "--page", "1", "--per-page", "20"],
            obj={"timeout": 20, "format": "table"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getCriticalPackages",
            path_params={},
            query_params={
                "page": 1,
                "per_page": 20,
            },
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_critical_packages_by_registry(self, mock_print_output, mock_api_factory):
        """Test getting critical packages filtered by registry."""
        mock_api_factory.call.return_value = [
            {
                "ecosystem": "npm",
                "name": "lodash",
                "critical": True,
                "dependent_packages_count": 100000,
            },
        ]

        result = self.runner.invoke(
            self.packages_group,
            ["get_critical_packages", "--registry", "npmjs.org"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getCriticalPackages",
            path_params={},
            query_params={
                "registry": "npmjs.org",
            },
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_critical_sole_maintainers(self, mock_print_output, mock_api_factory):
        """Test getting critical packages with sole maintainers."""
        mock_api_factory.call.return_value = [
            {
                "ecosystem": "npm",
                "name": "some-package",
                "critical": True,
                "maintainers": [{"login": "sole-maintainer"}],
            },
        ]

        result = self.runner.invoke(
            self.packages_group,
            ["get_critical_sole_maintainers"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getCriticalSoleMaintainers",
            path_params={},
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_critical_maintainers(self, mock_print_output, mock_api_factory):
        """Test getting unique maintainers of critical packages."""
        mock_api_factory.call.return_value = [
            {
                "login": "maintainer1",
                "name": "Maintainer One",
                "packages_count": 5,
                "packages": [],
            },
            {
                "login": "maintainer2",
                "name": "Maintainer Two",
                "packages_count": 3,
                "packages": [],
            },
        ]

        result = self.runner.invoke(
            self.packages_group,
            ["get_critical_maintainers", "--sort", "packages_count", "--order", "desc"],
            obj={"timeout": 20, "format": "table"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getCriticalMaintainers",
            path_params={},
            query_params={
                "sort": "packages_count",
                "order": "desc",
            },
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_registry_package_codemeta(self, mock_print_output, mock_api_factory):
        """Test getting CodeMeta metadata for a package."""
        mock_api_factory.call.return_value = {
            "@context": "https://w3id.org/codemeta/3.0",
            "@type": "SoftwareSourceCode",
            "identifier": "pkg:npm/lodash@4.17.21",
            "name": "lodash",
            "description": "Lodash modular utilities.",
            "version": "4.17.21",
            "license": "https://spdx.org/licenses/MIT",
            "codeRepository": "https://github.com/lodash/lodash",
        }

        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package_code_meta", "npm", "lodash"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getRegistryPackageCodeMeta",
            path_params={
                "registryName": "npm",
                "packageName": "lodash",
            },
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_critical_packages_list(self, mock_print_output, mock_api_factory):
        """Test listing critical packages (new endpoint)."""
        mock_api_factory.call.return_value = [
            {"name": "lodash", "ecosystem": "npm", "dependent_packages_count": 100000},
        ]

        result = self.runner.invoke(
            self.packages_group,
            ["get_critical_packages_list", "--page", "1", "--per-page", "10", "--sort", "downloads", "--order", "desc"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getCriticalPackagesList",
            path_params={},
            query_params={"page": 1, "per_page": 10, "sort": "downloads", "order": "desc"},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_critical_packages_list_with_funding_filter(self, mock_print_output, mock_api_factory):
        """Test listing critical packages filtered by funding."""
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.packages_group,
            ["get_critical_packages_list", "--funding", "true"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getCriticalPackagesList",
            path_params={},
            query_params={"funding": True},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_registry_package_version_code_meta(self, mock_print_output, mock_api_factory):
        """Test getting CodeMeta metadata for a specific version."""
        mock_api_factory.call.return_value = {
            "@context": "https://w3id.org/codemeta/3.0",
            "@type": "SoftwareSourceCode",
            "name": "lodash",
            "version": "4.17.21",
        }

        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package_version_code_meta", "npm", "lodash", "4.17.21"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getRegistryPackageVersionCodeMeta",
            path_params={
                "registryName": "npm",
                "packageName": "lodash",
                "versionNumber": "4.17.21",
            },
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_registries_with_ecosystem_filter(self, mock_print_output, mock_api_factory):
        """Test getting registries filtered by ecosystem."""
        mock_api_factory.call.return_value = [
            {"name": "npmjs.org", "ecosystem": "npm", "packages_count": 2000000},
        ]

        result = self.runner.invoke(
            self.packages_group,
            ["get_registries", "--ecosystem", "npm"],
            obj={"timeout": 20, "format": "table"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getRegistries",
            path_params={},
            query_params={"ecosystem": "npm"},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_dependencies_with_flags(self, mock_print_output, mock_api_factory):
        """Test get_dependencies with explicit --ecosystem and --package-name flags."""
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.packages_group,
            ["get_dependencies", "--package-name", "axios", "--ecosystem", "npmjs.org"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getDependencies",
            path_params={},
            query_params={"package_name": "axios", "ecosystem": "npmjs.org"},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_dependencies_with_version_id(self, mock_print_output, mock_api_factory):
        """Test get_dependencies forwards --version-id as an integer filter."""
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.packages_group,
            ["get_dependencies", "--version-id", "12345"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getDependencies",
            path_params={},
            query_params={"version_id": 12345},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_dependencies_with_purl(self, mock_print_output, mock_api_factory):
        """Test get_dependencies decomposes --purl into ecosystem and package_name."""
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.packages_group,
            ["get_dependencies", "--purl", "pkg:npm/axios@1.7.9"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getDependencies",
            path_params={},
            query_params={"ecosystem": "npm", "package_name": "axios"},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_dependencies_with_scoped_purl(self, mock_print_output, mock_api_factory):
        """Test get_dependencies preserves scoped package names from PURL."""
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.packages_group,
            ["get_dependencies", "--purl", "pkg:npm/@babel/core@7.22.0"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getDependencies",
            path_params={},
            query_params={"ecosystem": "npm", "package_name": "@babel/core"},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_dependencies_explicit_flags_override_purl(self, mock_print_output, mock_api_factory):
        """Test explicit --ecosystem/--package-name win over PURL-derived values."""
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.packages_group,
            [
                "get_dependencies",
                "--purl",
                "pkg:npm/axios@1.7.9",
                "--ecosystem",
                "npm",
                "--package-name",
                "lodash",
            ],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getDependencies",
            path_params={},
            query_params={"ecosystem": "npm", "package_name": "lodash"},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    def test_get_dependencies_invalid_purl_raises(self):
        """Test that an unparseable --purl raises a UsageError."""
        result = self.runner.invoke(
            self.packages_group,
            ["get_dependencies", "--purl", "not-a-purl"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code != 0
        assert "Invalid PURL" in result.output

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_registry_package_dependent_packages_with_purl(self, mock_print_output, mock_api_factory):
        """Test get_registry_package_dependent_packages decomposes --purl into path params."""
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package_dependent_packages", "--purl", "pkg:npm/lodash", "--page", "2"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getRegistryPackageDependentPackages",
            path_params={"registryName": "npmjs.org", "packageName": "lodash"},
            query_params={"page": 2},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_registry_package_versions_with_purl(self, mock_print_output, mock_api_factory):
        """Test get_registry_package_versions decomposes --purl into path params."""
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package_versions", "--purl", "pkg:pypi/django@4.2.0"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getRegistryPackageVersions",
            path_params={"registryName": "pypi.org", "packageName": "django"},
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_registry_package_version_numbers_with_scoped_purl(self, mock_print_output, mock_api_factory):
        """Test get_registry_package_version_numbers preserves scoped package names from PURL."""
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package_version_numbers", "--purl", "pkg:npm/@babel/core"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getRegistryPackageVersionNumbers",
            path_params={"registryName": "npmjs.org", "packageName": "@babel/core"},
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_registry_package_version_numbers_with_positional(self, mock_print_output, mock_api_factory):
        """Test get_registry_package_version_numbers still accepts positional args."""
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package_version_numbers", "npmjs.org", "lodash"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getRegistryPackageVersionNumbers",
            path_params={"registryName": "npmjs.org", "packageName": "lodash"},
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    def test_get_registry_package_versions_missing_args(self):
        """Test error when neither --purl nor positional args provided."""
        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package_versions"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code != 0
        assert "Either --purl or both REGISTRY_NAME and PACKAGE_NAME arguments are required" in result.output

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_registry_package_versions_positional_overrides_purl(self, mock_print_output, mock_api_factory):
        """Test that positional args win over PURL-derived values on auto-generated wrapper."""
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package_versions", "--purl", "pkg:npm/lodash", "pypi.org", "django"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getRegistryPackageVersions",
            path_params={"registryName": "pypi.org", "packageName": "django"},
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    def test_get_registry_package_versions_invalid_purl_raises(self):
        """Test that an unparseable --purl raises a UsageError on auto-generated wrapper."""
        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package_versions", "--purl", "not-a-purl"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code != 0
        assert "Invalid PURL" in result.output

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_registry_package_latest_version_with_args(self, mock_print_output, mock_api_factory):
        """Test getting the latest version of a package by positional args."""
        mock_api_factory.call.return_value = {"number": "4.17.21", "dependencies": []}

        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package_latest_version", "npmjs.org", "lodash"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getRegistryPackageLatestVersion",
            path_params={"registryName": "npmjs.org", "packageName": "lodash"},
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_registry_package_latest_version_with_purl(self, mock_print_output, mock_api_factory):
        """Test get_registry_package_latest_version decomposes --purl into path params."""
        mock_api_factory.call.return_value = {"number": "4.17.21", "dependencies": []}

        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package_latest_version", "--purl", "pkg:npm/lodash"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getRegistryPackageLatestVersion",
            path_params={"registryName": "npmjs.org", "packageName": "lodash"},
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    def test_get_registry_package_latest_version_missing_args(self):
        """Test error when neither --purl nor positional args provided."""
        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package_latest_version"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code != 0
        assert "Either --purl or both REGISTRY_NAME and PACKAGE_NAME arguments are required" in result.output

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_registry_package_names_with_prefix_postfix(self, mock_print_output, mock_api_factory):
        """Test getting registry package names with prefix and postfix filters."""
        mock_api_factory.call.return_value = ["react-dom", "react-router-dom"]

        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package_names", "npmjs.org", "--prefix", "react", "--postfix", "dom"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getRegistryPackageNames",
            path_params={"registryName": "npmjs.org"},
            query_params={"prefix": "react", "postfix": "dom"},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_bulk_lookup_packages_sends_array_body(self, mock_print_output, mock_api_factory):
        """bulk_lookup_packages posts its array fields as a JSON request body."""
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.packages_group,
            [
                "bulk_lookup_packages",
                "--purls",
                "pkg:npm/a",
                "--purls",
                "pkg:npm/b",
                "--ecosystem",
                "npm",
            ],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "bulkLookupPackages",
            path_params={},
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
            body={"purls": ["pkg:npm/a", "pkg:npm/b"], "ecosystem": "npm"},
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_lookup_purl_passes_purl_as_query_param(self, mock_print_output, mock_api_factory):
        mock_api_factory.call.return_value = {"purl": "pkg:npm/lodash@4.17.20", "match_status": "matched"}

        result = self.runner.invoke(
            self.packages_group,
            ["lookup_purl", "--purl", "pkg:npm/lodash@4.17.20"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "lookupPurl",
            path_params={},
            query_params={"purl": "pkg:npm/lodash@4.17.20"},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )
        mock_print_output.assert_called_once()

    def test_lookup_purl_requires_purl(self):
        result = self.runner.invoke(self.packages_group, ["lookup_purl"], obj={"timeout": 20, "format": "json"})
        assert result.exit_code == 2
        assert "--purl" in result.output

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_bulk_lookup_purls_sends_array_body(self, mock_print_output, mock_api_factory):
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.packages_group,
            ["bulk_lookup_purls", "--purls", "pkg:npm/a@1.0.0", "--purls", "pkg:pypi/b@2.0.0"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "bulkLookupPurls",
            path_params={},
            query_params={},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
            body={"purls": ["pkg:npm/a@1.0.0", "pkg:pypi/b@2.0.0"]},
        )
        mock_print_output.assert_called_once()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    def test_bulk_lookup_purls_requires_purls(self, mock_api_factory):
        """purls is a required body field, so it is enforced before any request is sent."""
        result = self.runner.invoke(self.packages_group, ["bulk_lookup_purls"], obj={"timeout": 20, "format": "json"})

        assert result.exit_code == 2
        assert "--purls" in result.output
        mock_api_factory.call.assert_not_called()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    def test_lookup_purl_normalizes_purl(self, mock_api_factory):
        """The PURL is sent in canonical form, so lookups match the decomposing commands."""
        mock_api_factory.call.return_value = {}

        result = self.runner.invoke(
            self.packages_group,
            ["lookup_purl", "--purl", "pkg:NPM/Lodash@4.17.21"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0, result.output
        assert mock_api_factory.call.call_args.kwargs["query_params"] == {"purl": "pkg:npm/lodash@4.17.21"}

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    def test_lookup_purl_rejects_invalid_purl(self, mock_api_factory):
        """The API answers a malformed PURL with match_status "missing"; reject it locally instead."""
        result = self.runner.invoke(
            self.packages_group,
            ["lookup_purl", "--purl", "invalid-purl"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 2
        assert "Invalid PURL: 'invalid-purl'" in result.output
        mock_api_factory.call.assert_not_called()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    def test_lookup_purl_rejects_purl_breaking_type_rules(self, mock_api_factory):
        """A maven PURL without a namespace parses, but is still invalid; reject it before any request."""
        result = self.runner.invoke(
            self.packages_group,
            ["lookup_purl", "--purl", "pkg:maven/commons-lang3@3.12.0"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 2
        assert "Namespace is required for purl type: 'maven'" in result.output
        mock_api_factory.call.assert_not_called()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    def test_bulk_lookup_purls_normalizes_each_purl(self, mock_api_factory):
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.packages_group,
            ["bulk_lookup_purls", "--purls", "pkg:NPM/Lodash@4.17.21", "--purls", "pkg:npm/@babel/core@7.22.0"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0, result.output
        assert mock_api_factory.call.call_args.kwargs["body"] == {
            "purls": ["pkg:npm/lodash@4.17.21", "pkg:npm/%40babel/core@7.22.0"]
        }

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    def test_bulk_lookup_purls_rejects_invalid_purl(self, mock_api_factory):
        result = self.runner.invoke(
            self.packages_group,
            ["bulk_lookup_purls", "--purls", "pkg:npm/lodash", "--purls", "invalid-purl"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 2
        assert "Invalid PURL: 'invalid-purl'" in result.output
        mock_api_factory.call.assert_not_called()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    def test_bulk_lookup_packages_normalizes_purls(self, mock_api_factory):
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.packages_group,
            ["bulk_lookup_packages", "--purls", "pkg:NPM/Lodash", "--purls", "pkg:npm/@babel/core"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0, result.output
        assert mock_api_factory.call.call_args.kwargs["body"] == {"purls": ["pkg:npm/lodash", "pkg:npm/%40babel/core"]}

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    def test_bulk_lookup_packages_rejects_invalid_purl(self, mock_api_factory):
        """The API silently drops a malformed PURL from the results; reject it locally instead."""
        result = self.runner.invoke(
            self.packages_group,
            ["bulk_lookup_packages", "--purls", "pkg:npm/lodash", "--purls", "invalid-purl"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 2
        assert "Invalid PURL: 'invalid-purl'" in result.output
        mock_api_factory.call.assert_not_called()

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_search_packages_sends_repeated_keywords_under_spec_name(self, mock_print_output, mock_api_factory):
        """The spec's array parameter is "keywords[]"; the CLI exposes it as a repeatable --keywords."""
        mock_api_factory.call.return_value = {"total": 0, "results": [], "facets": {}}

        result = self.runner.invoke(
            self.packages_group,
            ["search_packages", "--q", "http", "--keywords", "cli", "--keywords", "python", "--critical", "true"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0, result.output
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "searchPackages",
            path_params={},
            query_params={"q": "http", "keywords[]": ["cli", "python"], "critical": True},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_search_packages_without_keywords_sends_no_keywords_param(self, mock_print_output, mock_api_factory):
        mock_api_factory.call.return_value = {"total": 0, "results": [], "facets": {}}

        result = self.runner.invoke(
            self.packages_group,
            ["search_packages", "--q", "http"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0, result.output
        assert mock_api_factory.call.call_args.kwargs["query_params"] == {"q": "http"}

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_registry_package_tags_maps_path_params(self, mock_print_output, mock_api_factory):
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package_tags", "npmjs.org", "express", "--per-page", "5"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0, result.output
        mock_api_factory.call.assert_called_once_with(
            "packages",
            "getRegistryPackageTags",
            path_params={"registryName": "npmjs.org", "packageName": "express"},
            query_params={"per_page": 5},
            timeout=mock.ANY,
            mailto=mock.ANY,
            base_url=mock.ANY,
        )

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_lookup_package_passes_compact(self, mock_print_output, mock_api_factory):
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.packages_group,
            ["lookup_package", "--purl", "pkg:npm/express", "--compact", "true"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0, result.output
        assert mock_api_factory.call.call_args.kwargs["query_params"] == {"purl": "pkg:npm/express", "compact": True}

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_sort_stays_free_text(self, mock_print_output, mock_api_factory):
        """The packages API accepts sort columns beyond the spec's enum (e.g. id), so --sort isn't a choice."""
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_packages", "npmjs.org", "--sort", "id"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0, result.output
        assert mock_api_factory.call.call_args.kwargs["query_params"] == {"sort": "id"}

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_boolean_options_work_as_bare_flags(self, mock_print_output, mock_api_factory):
        """`--compact` alone means true; it used to fail with "requires an argument"."""
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.packages_group,
            ["lookup_package", "--compact", "--purl", "pkg:npm/express"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0, result.output
        assert mock_api_factory.call.call_args.kwargs["query_params"] == {"compact": True, "purl": "pkg:npm/express"}

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_boolean_options_still_take_an_explicit_value(self, mock_print_output, mock_api_factory):
        mock_api_factory.call.return_value = {"total": 0, "results": [], "facets": {}}

        result = self.runner.invoke(
            self.packages_group,
            ["search_packages", "--q", "x", "--critical", "false"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0, result.output
        assert mock_api_factory.call.call_args.kwargs["query_params"] == {"q": "x", "critical": False}

    def test_boolean_option_help_shows_the_value_is_optional(self):
        result = self.runner.invoke(self.packages_group, ["lookup_package", "--help"])
        assert "--compact [BOOLEAN]" in result.output

    @mock.patch("ecosystems_cli.commands.execution.api_factory")
    @mock.patch("ecosystems_cli.commands.execution.print_output")
    def test_get_registry_package_tags_with_purl(self, mock_print_output, mock_api_factory):
        """Like its sibling registry/package commands, tags decomposes --purl into the path params."""
        mock_api_factory.call.return_value = []

        result = self.runner.invoke(
            self.packages_group,
            ["get_registry_package_tags", "--purl", "pkg:npm/%40babel/core", "--per-page", "2"],
            obj={"timeout": 20, "format": "json"},
        )

        assert result.exit_code == 0, result.output
        assert mock_api_factory.call.call_args.kwargs["path_params"] == {
            "registryName": "npmjs.org",
            "packageName": "@babel/core",
        }
        assert mock_api_factory.call.call_args.kwargs["query_params"] == {"per_page": 2}

    def test_get_registry_package_tags_needs_purl_or_both_args(self):
        result = self.runner.invoke(self.packages_group, ["get_registry_package_tags"], obj={"timeout": 20, "format": "json"})
        assert result.exit_code != 0
        assert "Either --purl or both REGISTRY_NAME and PACKAGE_NAME arguments are required" in result.output


def test_every_pass_through_purl_field_has_a_validating_cli_option():
    """The CLI validates every PASS_THROUGH_PURL_FIELDS entry, for any API."""
    from ecosystems_cli.cli import main
    from ecosystems_cli.commands.generator import APICommandGenerator
    from ecosystems_cli.commands.purl_options import PURL
    from ecosystems_cli.helpers.purl_parser import PASS_THROUGH_PURL_FIELDS

    for (api, operation_id), field in PASS_THROUGH_PURL_FIELDS.items():
        command = main.commands[api].commands[APICommandGenerator.operation_id_to_command_name(operation_id)]
        option = next(p for p in command.params if p.name == field)
        assert option.type is PURL, (api, operation_id)
