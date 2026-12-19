import customtkinter as ctk
from tkinter import ttk
from utils.periods import PERIOD_LABELS, periodStart

from ventesScreen.ventesDb import VentesDb


theme = ctk.ThemeManager.theme
accentColor = theme["CTkButton"]["fg_color"][1]
hoverColor = theme["CTkButton"]["hover_color"][1]
cardColor = theme["CTkFrame"]["top_fg_color"][1]
baseColor = theme["CTkFrame"]["fg_color"][1]
borderColor = theme["CTkEntry"]["border_color"][1]

# the value from the data base to the UI
SALE_STATUS = {"validee": ("validée", "validated"),
               "livree":  ("livrée",  "delivered")}

TOP_LIMIT = {"Top 5": 5, "Top 10": 10, "All": None}

def money(value):
    return f"{value:,.2f}".replace(",", " ")        # 1240 -> "1 240.00"

class ventScreen(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color=baseColor)

        self.ventesDb = VentesDb()
        self.sales = []

        # ============= the parent frame configure ==========
        self.columnconfigure(0, weight=3)      # date of the sales
        self.columnconfigure(1, weight=2)      # best-selling products
        self.rowconfigure(0, weight=0)         # header
        self.rowconfigure(1, weight=0)         # KPI cards
        self.rowconfigure(2, weight=1)         #    table

        # ====== header =========
        self.header = ctk.CTkFrame(self, fg_color="transparent")
        self.header.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 5), sticky="ew")
        self.header.columnconfigure(0, weight=1)

        self.title = ctk.CTkLabel(self.header, text="Sales", text_color=accentColor,
                                  font=("Impact", 28, "bold"))
        self.title.grid(row=0, column=0, sticky="w")
        self.subtitle = ctk.CTkLabel(self.header, text="Revenue, margin and best-selling products",
                                     text_color=("gray40", "gray60"), font=("Segoe UI", 13))
        self.subtitle.grid(row=1, column=0, sticky="w")

        self.countChip = ctk.CTkFrame(self.header, corner_radius=20, fg_color=accentColor)
        self.countChip.grid(row=0, column=1, rowspan=2, sticky="e")
        self.countLabel = ctk.CTkLabel(self.countChip, text="4 sales", text_color="white",
                                       font=("Segoe UI", 13, "bold"))
        self.countLabel.pack(padx=16, pady=6)

        # ====== KPI cards =========
        self.kpiRow = ctk.CTkFrame(self, fg_color="transparent")
        self.kpiRow.grid(row=1, column=0, columnspan=2, padx=10, pady=5, sticky="ew")
        for c in range(4):
            self.kpiRow.columnconfigure(c, weight=1)

        # (المفتاح, العنوان, القيمة التجريبية, السطر الصغير, لون القيمة)
        kpiData = [
            ("revenue", "Revenue",        "1 240.00 DH", "orders validated or delivered", accentColor),
            ("margin",  "Margin",         "453.00 DH",   "36.5 % of the revenue",         "#2ecc71"),
            ("count",   "Sales",          "4",           "validated + delivered",         ("gray10", "gray90")),
            ("average", "Average basket", "310.00 DH",   "revenue / number of sales",     ("gray10", "gray90")),
        ]
        self.kpiValues = {}        # القيم (Labels) اللي غادي نبدلوها
        self.kpiNotes = {}         # السطور الصغيرة
        for c, (key, label, value, note, color) in enumerate(kpiData):
            card = ctk.CTkFrame(self.kpiRow, fg_color=cardColor, corner_radius=15)
            card.grid(row=0, column=c, padx=5, sticky="ew")
            ctk.CTkLabel(card, text=label, text_color=("gray40", "gray60"),
                         font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=16, pady=(14, 0))
            self.kpiValues[key] = ctk.CTkLabel(card, text=value, text_color=color,
                                               font=("Segoe UI", 24, "bold"))
            self.kpiValues[key].pack(anchor="w", padx=16)
            self.kpiNotes[key] = ctk.CTkLabel(card, text=note, text_color=("gray40", "gray60"),
                                              font=("Segoe UI", 11))
            self.kpiNotes[key].pack(anchor="w", padx=16, pady=(0, 14))

        # ====== تاريخ المبيعات (يسار) =========
        self.historyCard = ctk.CTkFrame(self, corner_radius=15)
        self.historyCard.grid(row=2, column=0, padx=(10, 5), pady=(5, 10), sticky="nsew")
        self.historyCard.columnconfigure(0, weight=1)
        self.historyCard.rowconfigure(1, weight=1)

        self.historyBar = ctk.CTkFrame(self.historyCard, fg_color="transparent")
        self.historyBar.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 8), sticky="ew")
        self.historyBar.columnconfigure(0, weight=1)

        ctk.CTkLabel(self.historyBar, text="Sales history",
                     font=("Segoe UI", 16, "bold")).grid(row=0, column=0, sticky="w")
        self.clientSearch = ctk.CTkEntry(self.historyBar, placeholder_text="search by client ...",
                                         width=200, height=34, corner_radius=17,
                                         fg_color="transparent", border_width=2)
        self.clientSearch.grid(row=0, column=1, padx=(8, 0))
        self.periodFilter = ctk.CTkComboBox(self.historyBar,
                                            values=PERIOD_LABELS,
                                            state="readonly", width=140, height=34, border_width=2)
        self.periodFilter.set("All time")
        self.periodFilter.grid(row=0, column=2, padx=(8, 0))

        self.historyTable = ttk.Treeview(self.historyCard,
                                         columns=("id", "date", "client", "status", "revenue", "margin"),
                                         show="headings", height=8)
        self.historyTable.heading("id", text="Order")
        self.historyTable.heading("date", text="Date")
        self.historyTable.heading("client", text="Client")
        self.historyTable.heading("status", text="Status")
        self.historyTable.heading("revenue", text="Amount")
        self.historyTable.heading("margin", text="Margin")
        self.historyTable.column("id", width=60, anchor="center", stretch=False)
        self.historyTable.column("date", width=130, anchor="center")
        self.historyTable.column("client", width=170)
        self.historyTable.column("status", width=90, anchor="center")
        self.historyTable.column("revenue", width=90, anchor="center")
        self.historyTable.column("margin", width=90, anchor="center")
        self.historyTable.grid(row=1, column=0, padx=(15, 0), pady=(0, 15), sticky="nsew")

        self.historyScroll = ctk.CTkScrollbar(self.historyCard, command=self.historyTable.yview)
        self.historyScroll.grid(row=1, column=1, padx=(0, 10), pady=(0, 15), sticky="ns")
        self.historyTable.configure(yscrollcommand=self.historyScroll.set)

        # ====== المنتجات الأكثر مبيعا (يمين) =========
        self.topCard = ctk.CTkFrame(self, corner_radius=15)
        self.topCard.grid(row=2, column=1, padx=(5, 10), pady=(5, 10), sticky="nsew")
        self.topCard.columnconfigure(0, weight=1)
        self.topCard.rowconfigure(1, weight=1)

        self.topBar = ctk.CTkFrame(self.topCard, fg_color="transparent")
        self.topBar.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 8), sticky="ew")
        self.topBar.columnconfigure(0, weight=1)

        ctk.CTkLabel(self.topBar, text="Best-selling products",
                     font=("Segoe UI", 16, "bold")).grid(row=0, column=0, sticky="w")
        self.topFilter = ctk.CTkComboBox(self.topBar, values=["Top 5", "Top 10", "All"],
                                         state="readonly", width=110, height=34, border_width=2)
        self.topFilter.set("Top 5")
        self.topFilter.grid(row=0, column=1)

        self.topTable = ttk.Treeview(self.topCard,
                                     columns=("rank", "product", "qty", "revenue", "margin"),
                                     show="headings", height=8)
        self.topTable.heading("rank", text="#")
        self.topTable.heading("product", text="Product")
        self.topTable.heading("qty", text="Qty sold")
        self.topTable.heading("revenue", text="Revenue")
        self.topTable.heading("margin", text="Margin")
        self.topTable.column("rank", width=40, anchor="center", stretch=False)
        self.topTable.column("product", width=170)
        self.topTable.column("qty", width=70, anchor="center")
        self.topTable.column("revenue", width=90, anchor="center")
        self.topTable.column("margin", width=90, anchor="center")
        self.topTable.grid(row=1, column=0, padx=(15, 0), pady=(0, 15), sticky="nsew")

        self.topScroll = ctk.CTkScrollbar(self.topCard, command=self.topTable.yview)
        self.topScroll.grid(row=1, column=1, padx=(0, 10), pady=(0, 15), sticky="ns")
        self.topTable.configure(yscrollcommand=self.topScroll.set)

        # ====== ألوان الصفوف (zebra + الحالات) =========
        for table in (self.historyTable, self.topTable):
            table.tag_configure("even", background=baseColor)
            table.tag_configure("odd", background=cardColor)
        self.historyTable.tag_configure("validated", foreground="#3498db")
        self.historyTable.tag_configure("delivered", foreground="#2ecc71")

      # -------> calling the functions <----------------

        self.periodFilter.configure(command=lambda choice: self.refreshAll())
        self.topFilter.configure(command=lambda choice: self.refreshTop())

        self.clientSearch.bind("<KeyRelease>", self.refreshAll)

        self.refreshAll()



    def refreshSales(self):
        since = periodStart(self.periodFilter.get())
        keyword = self.clientSearch.get().strip()

        self.sales = self.ventesDb.getSales(since, keyword)
        self.historyTable.delete(*self.historyTable.get_children())

        for i, row in enumerate(self.sales):
            text, tag = SALE_STATUS.get(row[3], (str(row[3]), ""))
            zebra = "odd" if i % 2 else "even"
            self.historyTable.insert("", "end",
                                     values=(f"#{row[0]}", str(row[1]), row[2] or "", text,
                                             f"{float(row[4]):.2f}", f"{float(row[5]):.2f}"),
                                     tags=(zebra, tag) if tag else (zebra,))

        n = len(self.sales)
        self.countLabel.configure(text=f"{n} sale{'s' if n > 1 else ''}")
        self.updateKpis(self.sales) 

# ---> Update KPIs 
    def updateKpis(self, sales):
        revenue = sum(float(row[4]) for row in sales)
        margin = sum(float(row[5]) for row in sales)
        count = len(sales)

        average = revenue / count if count else 0.0
        percent = margin / revenue * 100 if revenue else 0.0

        self.kpiValues["revenue"].configure(text=f"{money(revenue)} DH")
        self.kpiValues["margin"].configure(text=f"{money(margin)} DH")
        self.kpiValues["count"].configure(text=str(count))
        self.kpiValues["average"].configure(text=f"{money(average)} DH")
        self.kpiNotes["margin"].configure(text=f"{percent:.1f} % of the revenue")


#---> Update Top Products Table
    def refreshTop(self):
        since = periodStart(self.periodFilter.get())
        keyword = self.clientSearch.get().strip()

        self.topTable.delete(*self.topTable.get_children())

        rows = self.ventesDb.getTopProducts(since, keyword)
        limit = TOP_LIMIT.get(self.topFilter.get())
        if limit:
            rows = rows[:limit]

        for i, row in enumerate(rows):
            self.topTable.insert("", "end",
                                 values=(i + 1, row[0] or "", int(row[1]),
                                         f"{float(row[2]):.2f}", f"{float(row[3]):.2f}"),
                                 tags=("odd" if i % 2 else "even",))

    #--> update all the cards
    def refreshAll(self, event=None):
        self.refreshSales()
        self.refreshTop()