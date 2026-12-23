"""Handler for advisories API operations."""

from .base import OperationHandler


class AdvisoriesOperationHandler(OperationHandler):
    """Handler for advisories API operations.

    The listing/lookup operations take only query parameters (handled by the
    default behavior); the others map a single value onto the path.
    """

    OPERATION_PARAMS = {
        "getAdvisory": [("advisoryUUID", ["advisoryuuid"])],
        "getAdvisoryRelatedPackages": [("advisoryUUID", ["advisoryuuid"])],
        "getAdvisoryDownstreamReleases": [("advisoryUUID", ["advisoryuuid"])],
        "getPatch": [("sha256", ["sha256"])],
        "getSource": [("sourceKind", ["sourcekind"])],
    }
