from rich.live import Live
from rich.table import Table
from rich.panel import Panel
from rich.layout import Layout
from rich.text import Text
from rich.align import Align
from rich.console import Group
import time

class Dashboard:
    def __init__(self, target_hash: str, hash_type: str, total_size: int):
        self.target_hash = target_hash
        self.hash_type = hash_type
        self.total_size = total_size
        self.start_time = time.time()
        self.hashes_computed = 0
        self.words_processed_size = 0
        self.found_password = None
        self.failed = False
        self.active = True
        
        # Setup Layout
        self.layout = Layout()
        self.layout.split_column(
            Layout(name="header", size=3),
            Layout(name="main"),
            Layout(name="footer", size=3)
        )
        
    def update_stats(self, hashes: int, size_processed: int):
        self.hashes_computed += hashes
        self.words_processed_size += size_processed
        
    def set_found(self, password: str):
        self.found_password = password
        self.active = False
        
    def set_failed(self):
        self.failed = True
        self.active = False
        
    def generate_layout(self) -> Layout:
        # Header
        header = Panel(
            Text(f"CRACKTON - Target: {self.target_hash[:16]}... | Type: {self.hash_type.upper()}", justify="center", style="bold cyan"),
            style="bold blue"
        )
        self.layout["header"].update(header)
        
        # Main body
        if self.found_password:
            elapsed = time.time() - self.start_time
            
            success_msg = Text.assemble(
                ("\n" + "★ " * 5 + " SUCCESS " + "★ " * 5 + "\n", "bold green"),
                ("\nPASSWORD DECRYPTED\n", "bold blink white"),
                (f"  {self.found_password}  ", "bold reverse green"),
                ("\n", "")
            )
            
            stats_table = Table(show_header=False, box=None, padding=(0, 2))
            stats_table.add_row("[bold yellow]Target Hash:[/bold yellow]", f"[white]{self.target_hash}[/white]")
            stats_table.add_row("[bold yellow]Hash Type:[/bold yellow]", f"[white]{self.hash_type.upper()}[/white]")
            stats_table.add_row("[bold yellow]Time Taken:[/bold yellow]", f"[white]{elapsed:.2f}s[/white]")
            stats_table.add_row("[bold yellow]Total Hashes:[/bold yellow]", f"[white]{self.hashes_computed:,}[/white]")
            
            main_content = Panel(
                Align.center(
                    Group(
                        Align.center(success_msg),
                        Align.center(Panel(stats_table, border_style="dim green", title="Final Statistics"))
                    ),
                    vertical="middle"
                ),
                title="[bold green] CRACKED [/bold green]",
                border_style="green"
            )
        elif self.failed:
            elapsed = time.time() - self.start_time
            
            fail_msg = Text.assemble(
                ("\n" + "✖ " * 5 + " EXHAUSTED " + "✖ " * 5 + "\n", "bold red"),
                ("\nWORDLIST COMPLETED\n", "bold white"),
                ("  NO MATCH FOUND  ", "bold reverse red"),
                ("\n", "")
            )
            
            stats_table = Table(show_header=False, box=None, padding=(0, 2))
            stats_table.add_row("[bold yellow]Target Hash:[/bold yellow]", f"[white]{self.target_hash}[/white]")
            stats_table.add_row("[bold yellow]Hashes Tried:[/bold yellow]", f"[white]{self.hashes_computed:,}[/white]")
            stats_table.add_row("[bold yellow]Total Time:[/bold yellow]", f"[white]{elapsed:.2f}s[/white]")
            
            main_content = Panel(
                Align.center(
                    Group(
                        Align.center(fail_msg),
                        Align.center(Panel(stats_table, border_style="dim red", title="Final Statistics"))
                    ),
                    vertical="middle"
                ),
                title="[bold red] FAILED [/bold red]",
                border_style="red"
            )
        else:
            elapsed = time.time() - self.start_time
            hps = self.hashes_computed / elapsed if elapsed > 0 else 0
            
            percentage = (self.words_processed_size / self.total_size) * 100 if self.total_size > 0 else 0
            
            table = Table(show_header=False, expand=True, box=None)
            table.add_column("Stat", style="bold yellow")
            table.add_column("Value", style="bold white")
            
            table.add_row("Status:", "[bold green]Running[/bold green]" if self.active else "[bold red]Stopped[/bold red]")
            table.add_row("Elapsed Time:", f"{elapsed:.2f}s")
            table.add_row("Speed:", f"{hps:,.0f} H/s")
            table.add_row("Wordlist Progress:", f"{percentage:.2f}% ({self.words_processed_size}/{self.total_size} bytes)")
            
            main_content = Panel(table, title="Live Statistics", border_style="yellow")
            
        self.layout["main"].update(main_content)
        
        # Footer
        footer = Panel(
            Text("Press Ctrl+C to stop and save checkpoint.", justify="center", style="dim"),
            style="dim"
        )
        self.layout["footer"].update(footer)
        
        return self.layout
