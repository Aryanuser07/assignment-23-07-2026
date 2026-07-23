#!/usr/bin/env python3
import sys
import argparse
from typing import Optional

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt, Confirm

from trading_bot.orders import OrderManager
from trading_bot.logging_config import logger

console = Console()

def display_welcome():
    console.print(
        Panel.fit(
            "[bold cyan]Binance Futures Testnet Trading Bot[/bold cyan]\n"
            "[dim]Place Market, Limit, and Stop-Limit orders on USDT-M Testnet[/dim]",
            border_style="cyan"
        )
    )

def render_order_result(result: dict):
    req = result["request_summary"]
    
    # Render Request Summary Table
    req_table = Table(title="[bold blue]Order Request Summary[/bold blue]", show_header=True, header_style="bold magenta")
    req_table.add_column("Field", style="cyan")
    req_table.add_column("Value", style="yellow")
    
    req_table.add_row("Symbol", str(req.get("symbol")))
    req_table.add_row("Side", str(req.get("side")))
    req_table.add_row("Order Type", str(req.get("type")))
    req_table.add_row("Quantity", str(req.get("quantity")))
    req_table.add_row("Price", str(req.get("price") or "N/A"))
    if req.get("stop_price"):
        req_table.add_row("Stop Price", str(req.get("stop_price")))
    req_table.add_row("Execution Mode", "[bold yellow]DRY-RUN (Simulated)[/bold yellow]" if req.get("dry_run") else "[bold green]LIVE TESTNET[/bold green]")
    
    console.print(req_table)
    console.print()

    if result["success"]:
        resp = result["response_details"]
        resp_table = Table(title="[bold green]Order Response Details[/bold green]", show_header=True, header_style="bold green")
        resp_table.add_column("Parameter", style="cyan")
        resp_table.add_column("Response Value", style="white")

        resp_table.add_row("Order ID", str(resp.get("orderId")))
        resp_table.add_row("Status", f"[bold green]{resp.get('status')}[/bold green]")
        resp_table.add_row("Executed Qty", str(resp.get("executedQty")))
        resp_table.add_row("Avg Executed Price", str(resp.get("avgPrice")))
        resp_table.add_row("Limit Price", str(resp.get("price")))
        resp_table.add_row("Client Order ID", str(resp.get("clientOrderId")))

        console.print(resp_table)
        console.print("\n[bold green]SUCCESS:[/bold green] Order placed successfully on Binance Futures Testnet!\n")
    else:
        console.print(f"[bold red]FAILURE:[/bold red] {result['error_type']}: {result['error']}\n", style="bold red")

def interactive_mode(order_mgr: OrderManager, dry_run_default: bool = False):
    display_welcome()
    console.print("[bold yellow]Interactive Prompt Mode[/bold yellow]\n")

    symbol = Prompt.ask("Enter Trading Pair Symbol", default="BTCUSDT").upper()
    side = Prompt.ask("Enter Order Side", choices=["BUY", "SELL"], default="BUY").upper()
    order_type = Prompt.ask("Enter Order Type", choices=["MARKET", "LIMIT", "STOP_LIMIT"], default="MARKET").upper()
    quantity = Prompt.ask("Enter Quantity", default="0.001")
    
    price = None
    stop_price = None
    
    if order_type in ["LIMIT", "STOP_LIMIT"]:
        price = Prompt.ask("Enter Limit Price")
    if order_type == "STOP_LIMIT":
        stop_price = Prompt.ask("Enter Stop Price")

    dry_run = Confirm.ask("Run in Dry-Run mode?", default=dry_run_default)

    console.print("\n[dim]Submitting order...[/dim]\n")
    result = order_mgr.create_order(
        symbol=symbol,
        side=side,
        order_type=order_type,
        quantity=quantity,
        price=price,
        stop_price=stop_price,
        dry_run=dry_run
    )
    render_order_result(result)

def main():
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Market Order (Dry-Run):
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --dry-run

  # Limit Order (Live Testnet):
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 95000

  # Stop-Limit Order:
  python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --price 94000 --stop-price 94500 --dry-run

  # Interactive mode:
  python cli.py --interactive
        """
    )

    parser.add_argument("-s", "--symbol", type=str, help="Trading pair symbol (e.g. BTCUSDT)")
    parser.add_argument("-d", "--side", type=str, choices=["BUY", "SELL", "buy", "sell"], help="Order side (BUY or SELL)")
    parser.add_argument("-t", "--type", type=str, choices=["MARKET", "LIMIT", "STOP_LIMIT", "market", "limit", "stop_limit"], help="Order type (MARKET, LIMIT, STOP_LIMIT)")
    parser.add_argument("-q", "--quantity", type=str, help="Order quantity (e.g. 0.001)")
    parser.add_argument("-p", "--price", type=str, help="Order price (required for LIMIT & STOP_LIMIT)")
    parser.add_argument("--stop-price", type=str, help="Stop trigger price (required for STOP_LIMIT)")
    parser.add_argument("--dry-run", action="store_true", help="Simulate order execution without hitting live testnet")
    parser.add_argument("-i", "--interactive", action="store_true", help="Launch interactive step-by-step CLI prompt")

    args = parser.parse_args()

    order_mgr = OrderManager()

    # If no flags provided or --interactive explicitly passed
    if args.interactive or (not args.symbol and not args.side and not args.type and not args.quantity):
        interactive_mode(order_mgr, dry_run_default=args.dry_run)
        return

    # Non-interactive CLI command execution
    display_welcome()

    result = order_mgr.create_order(
        symbol=args.symbol,
        side=args.side,
        order_type=args.type,
        quantity=args.quantity,
        price=args.price,
        stop_price=args.stop_price,
        dry_run=args.dry_run
    )

    render_order_result(result)

    if not result["success"]:
        sys.exit(1)

if __name__ == "__main__":
    main()
