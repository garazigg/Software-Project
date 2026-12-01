"""Orchestrator: connects the fs, schema and agreement modules."""


class Orchestrator:
    """Coordinates the whole workflow of crb."""

    def submit(self, path: str) -> str:
        """Store a new file and return its resource id."""
        raise NotImplementedError

    def check(self, resource_id: str) -> bool:
        """Run the Schema checks on a stored resource. Return True if it is valid."""
        raise NotImplementedError

    def agree(self, path_a: str, path_b: str) -> str:
        """Compute the agreement between two files and return the report path."""
        raise NotImplementedError

    def package(self, resource_id: str) -> str:
        """Bundle a resource with its reports and return the bundle path."""
        raise NotImplementedError

    def run(self, path: str) -> str:
        """Run the full workflow (submit, check, package) and return the bundle path."""
        raise NotImplementedError