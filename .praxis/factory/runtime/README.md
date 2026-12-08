# Factory Runtime

The runtime dependencies of the factory's scripts: what a script needs installed to run, kept apart from the scripts themselves ([.praxis/factory/scripts/README.md](../scripts/README.md)). It is a directory of the factory, not a product type.

The scripts use only the Python standard library, so nothing is kept here yet. A project whose scripts come to need a package or a system package keeps the list of them here, and any environment built from it, which is not committed.
