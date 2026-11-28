# import customtkinter as ctk

# class comScreen(ctk.CTkFrame):
#     def __init__(self, parent):
#         super().__init__(parent, fg_color="black")

import customtkinter as ctk
from tkinter import ttk

# ألوان كتجي من الـ theme (الوضع الداكن، الفهرس 1)
theme = ctk.ThemeManager.theme
accentColor = theme["CTkButton"]["fg_color"][1]
hoverColor = theme["CTkButton"]["hover_color"][1]
cardColor = theme["CTkFrame"]["top_fg_color"][1]
baseColor = theme["CTkFrame"]["fg_color"][1]
borderColor = theme["CTkEntry"]["border_color"][1]


class comScreen(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color=baseColor)

        # ============= the parent frame configure ==========
        self.columnconfigure(0, weight=0)      # بطاقة الطلبية الجديدة
        self.columnconfigure(1, weight=1)      # الجداول
        self.rowconfigure(0, weight=0)
        self.rowconfigure(1, weight=1)

        # ====== header =========
        self.header = ctk.CTkFrame(self, fg_color="transparent")
        self.header.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 5), sticky="ew")
        self.header.columnconfigure(0, weight=1)

        self.title = ctk.CTkLabel(self.header, text="Orders", text_color=accentColor,
                                  font=("Impact", 28, "bold"))
        self.title.grid(row=0, column=0, sticky="w")
        self.subtitle = ctk.CTkLabel(self.header, text="Create orders, add products, and track their status",
                                     text_color=("gray40", "gray60"), font=("Segoe UI", 13))
        self.subtitle.grid(row=1, column=0, sticky="w")

        self.totalChip = ctk.CTkFrame(self.header, corner_radius=20, fg_color=accentColor)
        self.totalChip.grid(row=0, column=1, rowspan=2, padx=(0, 8), sticky="e")
        self.totalLabel = ctk.CTkLabel(self.totalChip, text="4 orders", text_color="white",
                                       font=("Segoe UI", 13, "bold"))
        self.totalLabel.pack(padx=16, pady=6)

        self.pendingChip = ctk.CTkFrame(self.header, corner_radius=20, fg_color="#d68910")
        self.pendingChip.grid(row=0, column=2, rowspan=2, padx=(0, 8), sticky="e")
        self.pendingLabel = ctk.CTkLabel(self.pendingChip, text="1 pending", text_color="white",
                                         font=("Segoe UI", 13, "bold"))
        self.pendingLabel.pack(padx=16, pady=6)

        self.deliveredChip = ctk.CTkFrame(self.header, corner_radius=20, fg_color="#1e8449")
        self.deliveredChip.grid(row=0, column=3, rowspan=2, sticky="e")
        self.deliveredLabel = ctk.CTkLabel(self.deliveredChip, text="1 delivered", text_color="white",
                                           font=("Segoe UI", 13, "bold"))
        self.deliveredLabel.pack(padx=16, pady=6)

        # ====== form card (left): new order =========
        self.formCard = ctk.CTkFrame(self, fg_color=cardColor, corner_radius=15)
        self.formCard.grid(row=1, column=0, padx=(10, 5), pady=(5, 10), sticky="ns")
        self.formCard.columnconfigure(0, weight=1)
        self.formCard.columnconfigure(1, weight=1)

        ctk.CTkLabel(self.formCard, text="New order",
                     font=("Segoe UI", 16, "bold")).grid(row=0, column=0, columnspan=2,
                                                         padx=15, pady=(18, 4), sticky="w")

        ctk.CTkLabel(self.formCard, text="Client",
                     font=("Segoe UI", 12, "bold")).grid(row=1, column=0, columnspan=2,
                                                         padx=15, pady=(8, 2), sticky="w")
        self.clientCombo = ctk.CTkComboBox(self.formCard, values=["Ahmed Benali", "Sara El Idrissi", "Youssef Amrani"],
                                           state="readonly", width=300, height=36, border_width=2)
        self.clientCombo.set("Select a client")
        self.clientCombo.grid(row=2, column=0, columnspan=2, padx=15, sticky="ew")

        ctk.CTkLabel(self.formCard, text="Product",
                     font=("Segoe UI", 12, "bold")).grid(row=3, column=0, columnspan=2,
                                                         padx=15, pady=(10, 2), sticky="w")
        self.productCombo = ctk.CTkComboBox(self.formCard, values=["P001 - Jus d'orange", "P002 - Clavier USB"],
                                            state="readonly", width=300, height=36, border_width=2)
        self.productCombo.set("Select a product")
        self.productCombo.grid(row=4, column=0, columnspan=2, padx=15, sticky="ew")

        ctk.CTkLabel(self.formCard, text="Quantity",
                     font=("Segoe UI", 12, "bold")).grid(row=5, column=0, padx=15, pady=(10, 2), sticky="w")
        self.quantityEntry = ctk.CTkEntry(self.formCard, placeholder_text="ex: 3", width=100, height=36,
                                          fg_color="transparent", border_width=2)
        self.quantityEntry.grid(row=6, column=0, padx=(15, 5), sticky="ew")

        self.addLineBtn = ctk.CTkButton(self.formCard, text="Add line", height=36,
                                        font=ctk.CTkFont("monospace", 14, "bold"))
        self.addLineBtn.grid(row=6, column=1, padx=(5, 15), sticky="ew")

        # ---- السلة المؤقتة ----
        ctk.CTkLabel(self.formCard, text="Order lines",
                     font=("Segoe UI", 12, "bold")).grid(row=7, column=0, columnspan=2,
                                                         padx=15, pady=(14, 2), sticky="w")
        self.cartTable = ttk.Treeview(self.formCard, columns=("product", "qty", "price", "subtotal"),
                                      show="headings", height=5)
        self.cartTable.heading("product", text="Product")
        self.cartTable.heading("qty", text="Qty")
        self.cartTable.heading("price", text="Price")
        self.cartTable.heading("subtotal", text="Subtotal")
        self.cartTable.column("product", width=120)
        self.cartTable.column("qty", width=40, anchor="center")
        self.cartTable.column("price", width=60, anchor="center")
        self.cartTable.column("subtotal", width=70, anchor="center")
        self.cartTable.grid(row=8, column=0, columnspan=2, padx=15, sticky="ew")

        self.cartTotal = ctk.CTkLabel(self.formCard, text="Total : 345.00 DH",
                                      font=("Segoe UI", 16, "bold"))
        self.cartTotal.grid(row=9, column=0, columnspan=2, padx=15, pady=(10, 4), sticky="e")

        self.removeLineBtn = ctk.CTkButton(self.formCard, text="Remove line", height=36,
                                           fg_color="#b03a2e", hover_color="#922b21",
                                           font=ctk.CTkFont("monospace", 14, "bold"))
        self.removeLineBtn.grid(row=10, column=0, columnspan=2, padx=15, pady=(6, 4), sticky="ew")

        self.saveBtn = ctk.CTkButton(self.formCard, text="Save order", height=38,
                                     font=ctk.CTkFont("monospace", 14, "bold"))
        self.saveBtn.grid(row=11, column=0, columnspan=2, padx=15, pady=(4, 4), sticky="ew")

        self.newBtn = ctk.CTkButton(self.formCard, text="New", height=32,
                                    fg_color="transparent", hover_color=("gray75", "gray30"),
                                    text_color=("gray30", "gray70"))
        self.newBtn.grid(row=12, column=0, columnspan=2, padx=15, pady=(0, 15), sticky="ew")

        # ====== right side =========
        self.rightSide = ctk.CTkFrame(self, fg_color="transparent")
        self.rightSide.grid(row=1, column=1, padx=(5, 10), pady=(5, 10), sticky="nsew")
        self.rightSide.columnconfigure(0, weight=1)
        self.rightSide.rowconfigure(0, weight=1)
        self.rightSide.rowconfigure(1, weight=1)

        # ---- جدول الطلبيات ----
        self.ordersCard = ctk.CTkFrame(self.rightSide, corner_radius=15)
        self.ordersCard.grid(row=0, column=0, pady=(0, 5), sticky="nsew")
        self.ordersCard.columnconfigure(0, weight=1)
        self.ordersCard.rowconfigure(1, weight=1)

        self.ordersBar = ctk.CTkFrame(self.ordersCard, fg_color="transparent")
        self.ordersBar.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 8), sticky="ew")
        self.ordersBar.columnconfigure(0, weight=1)

        ctk.CTkLabel(self.ordersBar, text="All orders",
                     font=("Segoe UI", 16, "bold")).grid(row=0, column=0, sticky="w")
        self.orderSearch = ctk.CTkEntry(self.ordersBar, placeholder_text="search by client ...",
                                        width=220, height=34, corner_radius=17,
                                        fg_color="transparent", border_width=2)
        self.orderSearch.grid(row=0, column=1, padx=(8, 0))
        self.statusFilter = ctk.CTkComboBox(self.ordersBar,
                                            values=["All", "en attente", "validée", "livrée", "annulée"],
                                            state="readonly", width=140, height=34, border_width=2)
        self.statusFilter.set("All")
        self.statusFilter.grid(row=0, column=2, padx=(8, 0))

        self.ordersTable = ttk.Treeview(self.ordersCard,
                                        columns=("id", "date", "client", "status", "total"),
                                        show="headings", height=5)
        self.ordersTable.heading("id", text="ID")
        self.ordersTable.heading("date", text="Date")
        self.ordersTable.heading("client", text="Client")
        self.ordersTable.heading("status", text="Status")
        self.ordersTable.heading("total", text="Total")
        self.ordersTable.column("id", width=50, anchor="center", stretch=False)
        self.ordersTable.column("date", width=140, anchor="center")
        self.ordersTable.column("client", width=200)
        self.ordersTable.column("status", width=120, anchor="center")
        self.ordersTable.column("total", width=100, anchor="center")
        self.ordersTable.grid(row=1, column=0, padx=(15, 0), pady=(0, 15), sticky="nsew")

        self.ordersScroll = ctk.CTkScrollbar(self.ordersCard, command=self.ordersTable.yview)
        self.ordersScroll.grid(row=1, column=1, padx=(0, 10), pady=(0, 15), sticky="ns")
        self.ordersTable.configure(yscrollcommand=self.ordersScroll.set)

        # ---- تفاصيل الطلبية ----
        self.detailCard = ctk.CTkFrame(self.rightSide, corner_radius=15)
        self.detailCard.grid(row=1, column=0, pady=(5, 0), sticky="nsew")
        self.detailCard.columnconfigure(0, weight=1)
        self.detailCard.rowconfigure(1, weight=1)

        self.detailBar = ctk.CTkFrame(self.detailCard, fg_color="transparent")
        self.detailBar.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 8), sticky="ew")
        self.detailBar.columnconfigure(0, weight=1)

        ctk.CTkLabel(self.detailBar, text="Order details",
                     font=("Segoe UI", 16, "bold")).grid(row=0, column=0, sticky="w")
        self.newStatusCombo = ctk.CTkComboBox(self.detailBar,
                                              values=["en attente", "validée", "livrée", "annulée"],
                                              state="readonly", width=140, height=34, border_width=2)
        self.newStatusCombo.set("en attente")
        self.newStatusCombo.grid(row=0, column=1, padx=(8, 0))
        self.statusBtn = ctk.CTkButton(self.detailBar, text="Update status", width=130, height=34,
                                       font=ctk.CTkFont("monospace", 14, "bold"))
        self.statusBtn.grid(row=0, column=2, padx=(8, 0))

        self.detailTable = ttk.Treeview(self.detailCard,
                                        columns=("product", "qty", "price", "subtotal"),
                                        show="headings", height=5)
        self.detailTable.heading("product", text="Product")
        self.detailTable.heading("qty", text="Quantity")
        self.detailTable.heading("price", text="Unit price")
        self.detailTable.heading("subtotal", text="Subtotal")
        self.detailTable.column("product", width=260)
        self.detailTable.column("qty", width=90, anchor="center")
        self.detailTable.column("price", width=110, anchor="center")
        self.detailTable.column("subtotal", width=110, anchor="center")
        self.detailTable.grid(row=1, column=0, padx=(15, 0), pady=(0, 15), sticky="nsew")

        self.detailScroll = ctk.CTkScrollbar(self.detailCard, command=self.detailTable.yview)
        self.detailScroll.grid(row=1, column=1, padx=(0, 10), pady=(0, 15), sticky="ns")
        self.detailTable.configure(yscrollcommand=self.detailScroll.set)

        # ====== ألوان الصفوف (zebra + الحالات) =========
        for table in (self.cartTable, self.ordersTable, self.detailTable):
            table.tag_configure("even", background=baseColor)
            table.tag_configure("odd", background=cardColor)
        self.ordersTable.tag_configure("pending", foreground="#f39c12")
        self.ordersTable.tag_configure("validated", foreground="#3498db")
        self.ordersTable.tag_configure("delivered", foreground="#2ecc71")
        self.ordersTable.tag_configure("cancelled", foreground="#e74c3c")

        # ====== بيانات تجريبية (للشكل فقط) =========
        cartRows = [
            ("Jus d'orange 1L", 10, 12.00, 120.00),
            ("Clavier USB", 2, 95.00, 190.00),
            ("Cahier 96p", 5, 7.00, 35.00),
        ]
        for i, values in enumerate(cartRows):
            self.cartTable.insert("", "end", values=values, tags=("odd" if i % 2 else "even",))

        orderRows = [
            (1, "2026-11-10 09:30", "Ahmed Benali", "en attente", 345.00, "pending"),
            (2, "2026-11-11 14:10", "Sara El Idrissi", "validée", 780.00, "validated"),
            (3, "2026-11-12 11:00", "Youssef Amrani", "livrée", 150.00, "delivered"),
            (4, "2026-11-13 16:45", "Ahmed Benali", "annulée", 90.00, "cancelled"),
        ]
        for i, (id_, date, client, status, total, tag) in enumerate(orderRows):
            self.ordersTable.insert("", "end", values=(id_, date, client, status, total),
                                    tags=("odd" if i % 2 else "even", tag))

        for i, values in enumerate(cartRows):
            self.detailTable.insert("", "end", values=values, tags=("odd" if i % 2 else "even",))