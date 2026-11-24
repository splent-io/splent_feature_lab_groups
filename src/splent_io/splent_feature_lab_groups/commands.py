"""
CLI commands contributed by splent_feature_lab_groups.

These commands are auto-discovered by the framework and exposed in the
SPLENT CLI under the ``feature:lab_groups`` group.

Usage::

    splent feature:lab_groups hello
"""

import click


@click.command("hello")
def hello():
    """An example command. Replace it with your own."""
    click.echo("  Hello from splent_feature_lab_groups!")


cli_commands = [hello]
