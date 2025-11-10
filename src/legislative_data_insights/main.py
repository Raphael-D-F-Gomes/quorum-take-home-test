import click

from src.legislative_data_insights.data_analysis.get_insights import DataInsights
from src.legislative_data_insights.etl.writers import Writer


@click.group()
@click.option(
    "--validate-data/--skip-validate",
    default=True,
    show_default=True,
    help="Toggle validation before generating insights.",
)
@click.pass_context
def cli(ctx: click.Context, validate_data: bool) -> None:
    insights = DataInsights(validate_data)
    ctx.obj = insights


@cli.command(name="legislator-summary")
@click.pass_obj
def legislator_summary(insights: DataInsights) -> None:
    legislators_vote_count = insights.get_legislator_vote_summary()
    Writer().save_output_table("legislators-support-oppose-count", legislators_vote_count)
    click.echo("Legislator vote summary saved.")


@cli.command(name="bill-summary")
@click.pass_obj
def bill_summary(insights: DataInsights) -> None:
    bills_vote_count = insights.get_bills_vote_summary()
    Writer().save_output_table("bills", bills_vote_count)
    click.echo("Bill vote summary saved.")


def main() -> None:
    cli()


if __name__ == "__main__":
    main()
