"""``splent feature:lab_groups folders``: what each group shares, and where."""

import click


@click.command("folders")
def folders():
    """List the folders each workgroup shares with its sessions."""
    from splent_io.splent_feature_lab_groups.models import LabGroupFolder

    rows = LabGroupFolder.query.order_by(LabGroupFolder.name).all()
    if not rows:
        click.echo("  No group shares a folder.")
        return
    for f in rows:
        where = f.nodes or "every machine"
        click.echo(f"  ~/groups/{f.name:<16} {f.path}  ({f.workgroup.slug}; {where})")


cli_commands = [folders]
