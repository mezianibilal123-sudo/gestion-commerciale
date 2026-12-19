from datetime import datetime

import customtkinter as ctk
from tkinter import ttk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from clientsScreen.clientDb import clientDb
from dashboardScreen.statsDb import StatsDb
from utils.periods import PERIOD_LABELS, periodStart

# Colors from the theme (dark mode, index 1)
theme = ctk.ThemeManager.theme
accentColor = theme["CTkButton"]["fg_color"][1]
hoverColor = theme["CTkButton"]["hover_color"][1]
cardColor = theme["CTkFrame"]["top_fg_color"][1]
baseColor = theme["CTkFrame"]["fg_color"][1]
borderColor = theme["CTkEntry"]["border_color"][1]
textColor = theme["CTkLabel"]["text_color"][1]


# Matplotlib doesn't understand theme color names like "gray23", so convert to hex
def toHex(widget, color):
    r, g, b = widget.winfo_rgb(color)
    return f"#{r // 256:02x}{g // 256:02x}{b // 256:02x}"

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# Database value: (display text, color)
METHODS = {"especes":  ("Cash",          accentColor),
           "virement": ("Bank transfer", "#8e6bd8"),
           "carte":    ("Card",          "#d65db1"),
           "cheque":   ("Cheque",        "#f39c12")}

PAY_STATUSES = {"paye":     ("Paid",     "#2ecc71"),
                "partiel":  ("Partial",  "#f39c12"),
                "non_paye": ("Not paid", "#e74c3c")}


def money(value):
    return f"{value:,.2f}".replace(",", " ")           # 1240 -> "1 240.00"


# Progress bar row: name and value on top, bar below
def barRow(parent, row, name, valueText, ratio, color):
    box = ctk.CTkFrame(parent, fg_color="transparent")
    box.grid(row=row, column=0, pady=6, sticky="ew")
    box.columnconfigure(0, weight=1)
    ctk.CTkLabel(box, text=name, font=("Segoe UI", 12, "bold")).grid(row=0, column=0, sticky="w")
    ctk.CTkLabel(box, text=valueText, text_color=("gray40", "gray60"),
                 font=("Segoe UI", 11)).grid(row=0, column=1, sticky="e")
    bar = ctk.CTkProgressBar(box, height=10, progress_color=color)
    bar.set(ratio)
    bar.grid(row=1, column=0, columnspan=2, pady=(4, 0), sticky="ew")
    return box


class dashScreen(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color=baseColor)

        self.statsDb = StatsDb()
        self.clientDb = clientDb()
        self.clientMap = {}
        self.methodBoxes = []
        self.statusBoxes = []

        # Colors (hex)
        self.chartBg = toHex(self, cardColor)
        self.chartText = toHex(self, textColor)
        self.chartGrid = toHex(self, borderColor)
        self.chartMuted = "#9aa0a6"

        # ============= the parent frame configure ==========
        self.columnconfigure(0, weight=3)
        self.columnconfigure(1, weight=2)
        self.rowconfigure(0, weight=0)         # header
        self.rowconfigure(1, weight=0)         # cards
        self.rowconfigure(2, weight=3)         # charts
        self.rowconfigure(3, weight=2)         # tables

        # ====== header =========
        self.header = ctk.CTkFrame(self, fg_color="transparent")
        self.header.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 5), sticky="ew")
        self.header.columnconfigure(0, weight=1)

        self.title = ctk.CTkLabel(self.header, text="Statistics", text_color=accentColor,
                                  font=("Impact", 28, "bold"))
        self.title.grid(row=0, column=0, sticky="w")
        self.subtitle = ctk.CTkLabel(self.header, text="Sales, margin, payments and stock alerts",
                                     text_color=("gray40", "gray60"), font=("Segoe UI", 13))
        self.subtitle.grid(row=1, column=0, sticky="w")

        self.filters = ctk.CTkFrame(self.header, fg_color="transparent")
        self.filters.grid(row=0, column=1, rowspan=2, sticky="e")

        self.periodFilter = ctk.CTkComboBox(self.filters, values=PERIOD_LABELS,
                                            state="readonly", width=140, height=34, border_width=2)
        self.periodFilter.set("All time")
        self.periodFilter.grid(row=0, column=0, padx=(0, 8))

        self.clientFilter = ctk.CTkComboBox(self.filters, values=["All clients"],
                                            state="readonly", width=160, height=34, border_width=2)
        self.clientFilter.grid(row=0, column=1, padx=(0, 8))

        self.refreshBtn = ctk.CTkButton(self.filters, text="Refresh", width=110, height=34,
                                        corner_radius=17, font=ctk.CTkFont("monospace", 14, "bold"))
        self.refreshBtn.grid(row=0, column=2)

        # ====== KPI cards =========
        self.kpiRow = ctk.CTkFrame(self, fg_color="transparent")
        self.kpiRow.grid(row=1, column=0, columnspan=2, padx=10, pady=5, sticky="ew")
        for c in range(5):
            self.kpiRow.columnconfigure(c, weight=1)

        # (key, title, sample value, small note, value color)
        kpiData = [
            ("revenue",    "Revenue",         "1 240.00 DH", "4 validated or delivered orders", accentColor),
            ("margin",     "Margin",          "453.00 DH",   "36.5 % of the revenue",           "#2ecc71"),
            ("average",    "Average basket",  "310.00 DH",   "revenue / number of sales",       ("gray10", "gray90")),
            ("collection", "Collection rate", "34.7 %",      "paid 430.00 | remaining 810.00",  "#f39c12"),
            ("alerts",     "Stock alerts",    "3",           "1 out of stock, 2 low",           "#e74c3c"),
        ]
        self.kpiValues = {}        # Value labels we will update
        self.kpiNotes = {}         # Small note labels
        for c, (key, label, value, note, color) in enumerate(kpiData):
            card = ctk.CTkFrame(self.kpiRow, fg_color=cardColor, corner_radius=15)
            card.grid(row=0, column=c, padx=5, sticky="ew")
            ctk.CTkLabel(card, text=label, text_color=("gray40", "gray60"),
                         font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=16, pady=(14, 0))
            self.kpiValues[key] = ctk.CTkLabel(card, text=value, text_color=color,
                                               font=("Segoe UI", 22, "bold"))
            self.kpiValues[key].pack(anchor="w", padx=16)
            self.kpiNotes[key] = ctk.CTkLabel(card, text=note, text_color=("gray40", "gray60"),
                                              font=("Segoe UI", 11))
            self.kpiNotes[key].pack(anchor="w", padx=16, pady=(0, 14))

        # ====== charts =========
        self.chartCard = ctk.CTkFrame(self, fg_color=cardColor, corner_radius=15)
        self.chartCard.grid(row=2, column=0, padx=(10, 5), pady=5, sticky="nsew")
        self.chartCard.columnconfigure(0, weight=1)
        self.chartCard.rowconfigure(1, weight=1)

        self.chartTitle = ctk.CTkLabel(self.chartCard, text="Revenue and margin by month",
                                       font=("Segoe UI", 16, "bold"))
        self.chartTitle.grid(row=0, column=0, padx=15, pady=(15, 4), sticky="w")

        self.figure = Figure(figsize=(6, 3), dpi=100, layout="constrained")
        self.figure.patch.set_facecolor(self.chartBg)
        self.ax = self.figure.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(self.figure, master=self.chartCard)
        self.canvasWidget = self.canvas.get_tk_widget()
        self.canvasWidget.configure(bg=self.chartBg, highlightthickness=0)
        self.canvasWidget.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="nsew")

        # ====== Payments (right) =========
        self.payCard = ctk.CTkFrame(self, fg_color=cardColor, corner_radius=15)
        self.payCard.grid(row=2, column=1, padx=(5, 10), pady=5, sticky="nsew")
        self.payCard.columnconfigure(0, weight=1)
        self.payCard.columnconfigure(1, weight=1)

        ctk.CTkLabel(self.payCard, text="Payments and invoice status",
                     font=("Segoe UI", 16, "bold")).grid(row=0, column=0, columnspan=2,
                                                         padx=15, pady=(15, 8), sticky="w")

        self.methodList = ctk.CTkFrame(self.payCard, fg_color="transparent")
        self.methodList.grid(row=1, column=0, padx=(15, 8), pady=(0, 15), sticky="new")
        self.methodList.columnconfigure(0, weight=1)
        ctk.CTkLabel(self.methodList, text="Payment methods", text_color=("gray40", "gray60"),
                     font=("Segoe UI", 12)).grid(row=0, column=0, sticky="w")

        self.statusList = ctk.CTkFrame(self.payCard, fg_color="transparent")
        self.statusList.grid(row=1, column=1, padx=(8, 15), pady=(0, 15), sticky="new")
        self.statusList.columnconfigure(0, weight=1)
        ctk.CTkLabel(self.statusList, text="Invoice status", text_color=("gray40", "gray60"),
                     font=("Segoe UI", 12)).grid(row=0, column=0, sticky="w")

        # ====== Top 5 products (bottom left) =========
        self.productCard = ctk.CTkFrame(self, fg_color=cardColor, corner_radius=15)
        self.productCard.grid(row=3, column=0, padx=(10, 5), pady=(5, 10), sticky="nsew")
        self.productCard.columnconfigure(0, weight=1)
        self.productCard.rowconfigure(1, weight=1)

        ctk.CTkLabel(self.productCard, text="Top 5 best-selling products",
                     font=("Segoe UI", 16, "bold")).grid(row=0, column=0, columnspan=2,
                                                         padx=15, pady=(15, 8), sticky="w")
        self.productTable = ttk.Treeview(self.productCard,
                                         columns=("product", "qty", "price", "revenue", "margin"),
                                         show="headings", height=5)
        self.productTable.heading("product", text="Product")
        self.productTable.heading("qty", text="Qty sold")
        self.productTable.heading("price", text="Unit price")
        self.productTable.heading("revenue", text="Revenue")
        self.productTable.heading("margin", text="Margin")
        self.productTable.column("product", width=180)
        self.productTable.column("qty", width=70, anchor="center")
        self.productTable.column("price", width=90, anchor="center")
        self.productTable.column("revenue", width=90, anchor="center")
        self.productTable.column("margin", width=90, anchor="center")
        self.productTable.grid(row=1, column=0, padx=(15, 0), pady=(0, 15), sticky="nsew")

        self.productScroll = ctk.CTkScrollbar(self.productCard, command=self.productTable.yview)
        self.productScroll.grid(row=1, column=1, padx=(0, 10), pady=(0, 15), sticky="ns")
        self.productTable.configure(yscrollcommand=self.productScroll.set)

        # ====== Top 5 clients (bottom right) =========
        self.clientCard = ctk.CTkFrame(self, fg_color=cardColor, corner_radius=15)
        self.clientCard.grid(row=3, column=1, padx=(5, 10), pady=(5, 10), sticky="nsew")
        self.clientCard.columnconfigure(0, weight=1)
        self.clientCard.rowconfigure(1, weight=1)

        ctk.CTkLabel(self.clientCard, text="Top 5 clients",
                     font=("Segoe UI", 16, "bold")).grid(row=0, column=0, columnspan=2,
                                                         padx=15, pady=(15, 8), sticky="w")
        self.clientTable = ttk.Treeview(self.clientCard,
                                        columns=("client", "orders", "total", "last"),
                                        show="headings", height=5)
        self.clientTable.heading("client", text="Client")
        self.clientTable.heading("orders", text="Orders")
        self.clientTable.heading("total", text="Total purchases")
        self.clientTable.heading("last", text="Last order")
        self.clientTable.column("client", width=160)
        self.clientTable.column("orders", width=60, anchor="center")
        self.clientTable.column("total", width=110, anchor="center")
        self.clientTable.column("last", width=100, anchor="center")
        self.clientTable.grid(row=1, column=0, padx=(15, 0), pady=(0, 15), sticky="nsew")

        self.clientScroll = ctk.CTkScrollbar(self.clientCard, command=self.clientTable.yview)
        self.clientScroll.grid(row=1, column=1, padx=(0, 10), pady=(0, 15), sticky="ns")
        self.clientTable.configure(yscrollcommand=self.clientScroll.set)

        # ====== Row colors =========
        for table in (self.productTable, self.clientTable):
            table.tag_configure("even", background=baseColor)
            table.tag_configure("odd", background=cardColor)

        self.periodFilter.configure(command=lambda choice: self.refreshAll())
        self.clientFilter.configure(command=lambda choice: self.refreshAll())
        self.refreshBtn.configure(command=self.refreshAll)

        self.loadClients()
        self.refreshAll()

        
    
 
    # Draws revenue (bars) and margin (line). We will pass real data in T3
    def drawChart(self, months, revenue, margin):
        ax = self.ax
        ax.clear()
        ax.set_facecolor(self.chartBg)

        x = list(range(len(months)))
        ax.bar(x, revenue, color=accentColor, width=0.55, label="Revenue (DH)")
        ax.plot(x, margin, color="#2ecc71", marker="o", linewidth=2, label="Margin (DH)")

        ax.set_xticks(x)
        ax.set_xticklabels(months)
        ax.tick_params(colors=self.chartMuted, labelsize=9)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color=self.chartGrid, alpha=0.5, linewidth=0.6)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(self.chartGrid)

        legend = ax.legend(frameon=False, loc="upper left", fontsize=9)
        for text in legend.get_texts():
            text.set_color(self.chartText)

        self.canvas.draw_idle()



    def refreshKpis(self, since, idClient):
        revenue, count, margin = self.statsDb.getSummary(since, idClient)
        total, paid = self.statsDb.getCollection(since, idClient)
        out, low = self.statsDb.getStockAlerts()

        average = revenue / count if count else 0.0
        percent = margin / revenue * 100 if revenue else 0.0
        rate = paid / total * 100 if total else 0.0

        self.kpiValues["revenue"].configure(text=f"{money(revenue)} DH")
        self.kpiNotes["revenue"].configure(
            text=f"{count} validated or delivered order{'s' if count != 1 else ''}")
        self.kpiValues["margin"].configure(text=f"{money(margin)} DH")
        self.kpiNotes["margin"].configure(text=f"{percent:.1f} % of the revenue")
        self.kpiValues["average"].configure(text=f"{money(average)} DH")
        self.kpiValues["collection"].configure(text=f"{rate:.1f} %")
        self.kpiNotes["collection"].configure(
            text=f"paid {money(paid)} | remaining {money(total - paid)}")
        self.kpiValues["alerts"].configure(text=str(out + low))
        self.kpiNotes["alerts"].configure(text=f"{out} out of stock, {low} low")

    def refreshChart(self, idClient):
        revenue, margin = self.statsDb.getMonthly(idClient)
        self.chartTitle.configure(text=f"Revenue and margin by month ({datetime.now().year})")
        self.drawChart(MONTHS, revenue, margin)

        if not any(revenue):                       # No sales this year
            self.ax.text(0.5, 0.5, "No sales this year", transform=self.ax.transAxes,
                         ha="center", va="center", color=self.chartMuted)
            self.canvas.draw_idle()

    def refreshPayments(self, since, idClient):
        methods, statuses = self.statsDb.getPayments(since, idClient)
        self.fillBars(self.methodList, self.methodBoxes, METHODS, methods)
        self.fillBars(self.statusList, self.statusBoxes, PAY_STATUSES, statuses)

    # Deletes old bars and creates new ones
    def fillBars(self, parent, boxes, definitions, amounts):
        for box in boxes:
            box.destroy()
        boxes.clear()

        total = sum(amounts.values())
        for r, (key, (name, color)) in enumerate(definitions.items(), start=1):
            value = amounts.get(key, 0.0)
            ratio = value / total if total else 0.0
            text = f"{ratio * 100:.0f} % - {money(value)} DH"
            boxes.append(barRow(parent, r, name, text, ratio, color))


    def refreshTables(self, since, idClient):
        self.productTable.delete(*self.productTable.get_children())
        for i, row in enumerate(self.statsDb.getTopProducts(since, idClient)):
            self.productTable.insert("", "end",
                                     values=(row[0] or "", int(row[1]), f"{float(row[2]):.2f}",
                                             f"{float(row[3]):.2f}", f"{float(row[4]):.2f}"),
                                     tags=("odd" if i % 2 else "even",))

        self.clientTable.delete(*self.clientTable.get_children())
        for i, row in enumerate(self.statsDb.getTopClients(since, idClient)):
            self.clientTable.insert("", "end",
                                    values=(row[0] or "", int(row[1]), f"{float(row[2]):.2f}",
                                            str(row[3])[:10]),
                                    tags=("odd" if i % 2 else "even",))
            
        # Fills the client dropdown: {"Ahmed Benali (#1)": 1}
    def loadClients(self):
        self.clientMap = {}
        for row in self.clientDb.getClients():
            self.clientMap[f"{row[1]} (#{row[0]})"] = row[0]
        self.clientFilter.configure(values=["All clients"] + list(self.clientMap.keys()))
        self.clientFilter.set("All clients")

    # Reads the filters: (start date, client ID)
    def readFilters(self):
        since = periodStart(self.periodFilter.get())
        idClient = self.clientMap.get(self.clientFilter.get())          # None if All clients
        return since, idClient

    # Refreshes the whole screen
    def refreshAll(self, event=None):
        since, idClient = self.readFilters()
        self.refreshKpis(since, idClient)
        self.refreshChart(idClient)
        self.refreshPayments(since, idClient)
        self.refreshTables(since, idClient)