import customtkinter as ctk
from tkinter import ttk
from tkinter import ttk, messagebox
from commandesScreen.commandDb import CommandDb
from produitsScreen.productDb import ProductDb
from clientsScreen.clientDb import clientDb
from datetime import date
from utils.dates import parseDate

from utils.periods import PERIOD_LABELS, periodStart
from utils.periods import PERIOD_LABELS, periodStart, normalizeDate
from utils.search import makeSearchable

theme = ctk.ThemeManager.theme
accentColor = theme["CTkButton"]["fg_color"][1]
hoverColor = theme["CTkButton"]["hover_color"][1]
cardColor = theme["CTkFrame"]["top_fg_color"][1]
baseColor = theme["CTkFrame"]["fg_color"][1]
borderColor = theme["CTkEntry"]["border_color"][1]

STATUS = {"en_attente": ("en attente", "pending"),
          "validee":    ("validée",    "validated"),
          "livree":     ("livrée",     "delivered"),
          "annulee":    ("annulée",    "cancelled")}

TEXT_TO_DB = {text: db for db, (text, tag) in STATUS.items()}


class comScreen(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color=baseColor)

        self.commandDb = CommandDb()

        self.totalLinePrice = 0.0
        self.selectedOrderId = None
        #------> bring the product name and the client map 
        self.productDb = ProductDb()
        self.productMap = {}

        self.clientDb = clientDb()
        self.clientMap = {}

        # ============= the parent frame configure ==========
        self.columnconfigure(0, weight=0)      
        self.columnconfigure(1, weight=1)    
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
                     font=("Segoe UI", 16, "bold")).grid(row=0, column=0, padx=15,
                                                         pady=(18, 4), sticky="w")
        # order date + "Today" shortcut, on the same row as the title
        self.dateBox = ctk.CTkFrame(self.formCard, fg_color="transparent")
        self.dateBox.grid(row=0, column=1, padx=(5, 15), pady=(18, 4), sticky="e")
        self.dateEntry = ctk.CTkEntry(self.dateBox, width=100, height=30,
                                      fg_color="transparent", border_width=2)
        self.dateEntry.grid(row=0, column=0, padx=(0, 5))
        ctk.CTkButton(self.dateBox, text="Today", width=55, height=30,
                      command=self.setToday).grid(row=0, column=1)
        self.setToday()
        ctk.CTkLabel(self.formCard, text="Client",
                     font=("Segoe UI", 12, "bold")).grid(row=1, column=0, columnspan=2,
                                                         padx=15, pady=(8, 2), sticky="w")
        self.clientCombo = ctk.CTkComboBox(self.formCard, values=[""],
                                           state="readonly", width=300, height=36, border_width=2)
        self.clientCombo.set("Select a client")
        self.clientCombo.grid(row=2, column=0, columnspan=2, padx=15, sticky="ew")

        ctk.CTkLabel(self.formCard, text="Product",
                     font=("Segoe UI", 12, "bold")).grid(row=3, column=0, columnspan=2,
                                                         padx=15, pady=(10, 2), sticky="w")
        self.productCombo = ctk.CTkComboBox(self.formCard, values=[""],
                                            state="readonly", width=300, height=36, border_width=2)
        self.productCombo.set("Select a product")
        self.productCombo.grid(row=4, column=0, columnspan=2, padx=15, sticky="ew")

        ctk.CTkLabel(self.formCard, text="Quantity",
                     font=("Segoe UI", 12, "bold")).grid(row=5, column=0, padx=15, pady=(10, 2), sticky="w")
        self.quantityEntry = ctk.CTkEntry(self.formCard, placeholder_text="ex: 3", width=100, height=36,
                                          fg_color="transparent", border_width=2)
        self.quantityEntry.grid(row=6, column=0, padx=(15, 5), sticky="ew")

        self.addLineBtn = ctk.CTkButton(self.formCard, text="Add line", height=36,
                                        font=ctk.CTkFont("monospace", 14, "bold"), command=self.addLineButton)
        self.addLineBtn.grid(row=6, column=1, padx=(5, 15), sticky="ew")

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

        self.cartTotal = ctk.CTkLabel(self.formCard, text=f"Total : {self.totalLinePrice:.2f} DH",
                                      font=("Segoe UI", 16, "bold"))
        self.cartTotal.grid(row=9, column=0, columnspan=2, padx=15, pady=(10, 4), sticky="e")

        self.removeLineBtn = ctk.CTkButton(self.formCard, text="Remove line", height=36,
                                           fg_color="#b03a2e", hover_color="#922b21",
                                           font=ctk.CTkFont("monospace", 14, "bold"), command=self.removeLine)
        self.removeLineBtn.grid(row=10, column=0, columnspan=2, padx=15, pady=(6, 4), sticky="ew")

        self.saveBtn = ctk.CTkButton(self.formCard, text="Save order", height=38,
                                     font=ctk.CTkFont("monospace", 14, "bold"), command=self.saveOrder)
        self.saveBtn.grid(row=11, column=0, columnspan=2, padx=15, pady=(4, 4), sticky="ew")

        self.newBtn = ctk.CTkButton(self.formCard, text="New", height=32,
                                    fg_color="transparent", hover_color=("gray75", "gray30"),
                                    text_color=("gray30", "gray70"), command=self.clearEntrys)
        self.newBtn.grid(row=12, column=0, columnspan=2, padx=15, pady=(0, 15), sticky="ew")

        # ====== right side =========
        self.rightSide = ctk.CTkFrame(self, fg_color="transparent")
        self.rightSide.grid(row=1, column=1, padx=(5, 10), pady=(5, 10), sticky="nsew")
        self.rightSide.columnconfigure(0, weight=1)
        self.rightSide.rowconfigure(0, weight=1)
        self.rightSide.rowconfigure(1, weight=1)

        # ---- table orders----
        self.ordersCard = ctk.CTkFrame(self.rightSide, corner_radius=15)
        self.ordersCard.grid(row=0, column=0, pady=(0, 5), sticky="nsew")
        self.ordersCard.columnconfigure(0, weight=1)
        self.ordersCard.rowconfigure(1, weight=1)

        self.ordersBar = ctk.CTkFrame(self.ordersCard, fg_color="transparent")
        self.ordersBar.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 8), sticky="ew")
        self.ordersBar.columnconfigure(0, weight=1)

        ctk.CTkLabel(self.ordersBar, text="All orders",
                     font=("Segoe UI", 16, "bold")).grid(row=0, column=0, sticky="w")

        self.orderSearch = ctk.CTkEntry(self.ordersBar, placeholder_text="search by client or date (2026-11-16) ",
                                        width=300, height=34, corner_radius=17,
                                        fg_color="transparent", border_width=2)
        self.orderSearch.grid(row=0, column=1, padx=(8, 0))
        self.statusFilter = ctk.CTkComboBox(self.ordersBar,
                                            values=["All"] + list(TEXT_TO_DB.keys()),
                                            state="readonly", width=180, height=34, border_width=2)
        self.statusFilter.set("All")
        self.statusFilter.grid(row=0, column=2, padx=(8, 0))
        self.dateFilter = ctk.CTkComboBox(self.ordersBar, values=PERIOD_LABELS,
                                          state="readonly", width=130, height=34, border_width=2)
        self.dateFilter.set("All time")
        self.dateFilter.grid(row=0, column=3, padx=(8, 0))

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

        # ---- order details ----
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
                                              values=list(TEXT_TO_DB.keys()),
                                              state="readonly", width=140, height=34, border_width=2)
        self.newStatusCombo.set("Select status")
        self.newStatusCombo.grid(row=0, column=1, padx=(8, 0))

        self.statusBtn = ctk.CTkButton(self.detailBar, text="Update status", width=130, height=34,
                                       font=ctk.CTkFont("monospace", 14, "bold"), command=self.changeStatus)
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

        # ====== row colors (zebra + statuses) =========
        for table in (self.cartTable, self.ordersTable, self.detailTable):
            table.tag_configure("even", background=baseColor)
            table.tag_configure("odd", background=cardColor)
        self.ordersTable.tag_configure("pending", foreground="#f39c12")
        self.ordersTable.tag_configure("validated", foreground="#3498db")
        self.ordersTable.tag_configure("delivered", foreground="#2ecc71")
        self.ordersTable.tag_configure("cancelled", foreground="#e74c3c")

        # =================== catr for the line =============================================
        self.cartRows = []
            
        orderRows = []

        for i, (id_, date, client, status, total, tag) in enumerate(orderRows):
            self.ordersTable.insert("", "end", values=(id_, date, client, status, total),
                                    tags=("odd" if i % 2 else "even", tag))

               # ====== the events and the def runing here : =========
        self.ordersTable.bind("<<TreeviewSelect>>", self.onOrderSelect)
        self.orderSearch.bind("<KeyRelease>", lambda event: self.refreshOrders())
        self.statusFilter.configure(command=lambda choice: self.refreshOrders())
        self.dateFilter.configure(command=lambda choice: self.refreshOrders())

        makeSearchable(self.clientCombo, lambda: self.clientSearchMap, "Select a client")
        makeSearchable(self.productCombo, lambda: {k: k for k in self.productMap},
                       "Select a product")

        self.refreshOrders()
        self.loadClients()
        self.loadProducts()

    #================== the buttons functions  ====================
    def addLineButton(self):
        product = self.productMap.get(self.productCombo.get())
        if product is None:
            messagebox.showwarning("Attention", "Select a product.")
            return
        productName = product[2]            # designation

        try:
            quantity = int(self.quantityEntry.get())
        except ValueError:
            messagebox.showwarning("Attention", "Quantity must be a whole number.")
            return
        if quantity <= 0:
            messagebox.showwarning("Attention", "Quantity must be greater than 0.")
            return
        idProduit, price = product[0], float(product[4])      # product[4] = prix_vente

        for i, line in enumerate(self.cartRows):
            if line[0] == idProduit:                           # we use this condetion to cheek if the prodoct is  
                quantity += line[2]                            # alrady in the cart so we add jsut the quantity
                self.cartRows[i] = (idProduit, productName, quantity, price, quantity * price)
                break
        else:
            self.cartRows.append((idProduit, productName, quantity, price, quantity * price))
        
        self.productCombo.set("Select a product")
        self.quantityEntry.delete(0, "end")
        self.refreshCart()

    def refreshCart(self):                          # def for refreshing the cart in the left of you broo
        for item in self.cartTable.get_children():
            self.cartTable.delete(item)

        for i, line in enumerate(self.cartRows):
            self.cartTable.insert("", "end", values=line[1:],       
                                  tags=("odd" if i % 2 else "even",))

        self.totalLinePrice = sum(line[4] for line in self.cartRows)
        self.cartTotal.configure(text=f"Total : {self.totalLinePrice:.2f} DH")

    def removeLine(self):
        selection = self.cartTable.selection()
        if not selection:
            messagebox.showwarning("Attention", "Select a line to remove.")
            return

        del self.cartRows[self.cartTable.index(selection[0])]
        self.refreshCart()

    def saveOrder(self):
        idClient = self.clientMap.get(self.clientCombo.get())

        if idClient is None:
            messagebox.showwarning("Attention", "Select a client")
            return

        if not self.cartRows:
            messagebox.showwarning("Attention", "Add at least one product to the order")
            return
        
        orderDate = parseDate(self.dateEntry.get())
        if orderDate is None:
            messagebox.showwarning("Attention", "Order date must look like 2026-12-22.")
            return
        if orderDate > date.today():
            messagebox.showwarning("Attention", "Order date cannot be in the future.")
            return

        ok, result = self.commandDb.createOrder(idClient, self.cartRows, orderDate)
        if ok:
            self.clearEntrys()
            self.refreshOrders()
            messagebox.showinfo("Success", "Order saved successfully.")
        else:
            messagebox.showerror("Error", result)

    def changeStatus(self):
        # 1) read
        if self.selectedOrderId is None:
            messagebox.showwarning("Attention", "Select an order first.")
            return

        newStatus = TEXT_TO_DB.get(self.newStatusCombo.get())
        if newStatus is None:
            messagebox.showwarning("Attention", "Select the new status.")
            return

        # 2) confirm
        if not messagebox.askyesno("Confirm",
                                   f"Change order #{self.selectedOrderId} to '{self.newStatusCombo.get()}' ?"):
            return

        # 3) save
        orderId = self.selectedOrderId
        ok, message = self.commandDb.updateStatus(orderId, newStatus)

        if ok:
            # 4) update
            self.refreshOrders()
            self.newStatusCombo.set("Select status")
            self.reselectOrder(orderId)
        else:
            messagebox.showerror("Error", message)

    # we reselect the order in the table after updating
    def reselectOrder(self, orderId):
        for item in self.ordersTable.get_children():
            if int(self.ordersTable.item(item, "values")[0]) == orderId:
                self.ordersTable.selection_set(item)
                self.ordersTable.see(item)
                return


    #---------------> helpers functions <-------------

    def refreshOrders(self):
        self.selectedOrderId = None
        self.ordersTable.delete(*self.ordersTable.get_children())
        self.detailTable.delete(*self.detailTable.get_children())

        words = [normalizeDate(w) for w in self.orderSearch.get().strip().lower().split()]
        wanted = TEXT_TO_DB.get(self.statusFilter.get())
        since = periodStart(self.dateFilter.get())

        orders = self.commandDb.getOrders()
        pending = delivered = 0
        shown = 0

        for row in orders:
            text, tag = STATUS.get(row[3], (str(row[3]), ""))

            if tag == "pending":
                pending += 1
            elif tag == "delivered":
                delivered += 1

            haystack = f"{row[2] or ''} {row[1]}".lower()
            
            if words and not all(w in haystack for w in words):
                continue
            if wanted and row[3] != wanted:
                continue
            if since and row[1] < since:
                continue
            zebra = "odd" if shown % 2 else "even"
            shown += 1

            self.ordersTable.insert("", "end",
                                    values=(row[0], str(row[1]), row[2] or "", text,
                                            f"{float(row[4] or 0):.2f}"),
                                    tags=(zebra, tag) if tag else (zebra,))
        self.totalLabel.configure(text=f"{len(orders)} orders")
        self.pendingLabel.configure(text=f"{pending} pending")
        self.deliveredLabel.configure(text=f"{delivered} delivered")


    def clearEntrys(self):
        self.clientCombo.set("Select a client")
        self.productCombo.set("Select a product")
        self.quantityEntry.delete(0, "end")
        self.cartRows = []
        self.refreshCart()
        self.setToday()

    def setToday(self):
        self.dateEntry.delete(0, "end")
        self.dateEntry.insert(0, date.today().isoformat())

    def onSelectedLineTable(self, event):  
        line = self.cartTable.selection()
        if not line:
                return None
        item = self.cartTable.item(line[0])
        values = item.get("values") or []
        return values[0] if values else None
    

    def onOrderSelect(self, event):
        selection = self.ordersTable.selection()
        if not selection:
            return
        self.selectedOrderId = int(self.ordersTable.item(selection[0], "values")[0])
        self.refreshDetails()

    def refreshDetails(self):                        # --> this function refreshes the details table when an order is selected
        self.detailTable.delete(*self.detailTable.get_children())
        if self.selectedOrderId is None:
            return

        for i, row in enumerate(self.commandDb.getOrderLines(self.selectedOrderId)):
            self.detailTable.insert("", "end",
                                    values=(row[0] or "", row[1],
                                            f"{float(row[2]):.2f}", f"{float(row[3]):.2f}"),
                                    tags=("odd" if i % 2 else "even",))
            
    def loadClients(self):
        self.clientMap = {}
        self.clientSearchMap = {}
        for row in self.clientDb.getClients():
            shown = f"{row[1]} (#{row[0]})"
            self.clientMap[shown] = row[0]
            self.clientSearchMap[shown] = f"{shown} {row[2] or ''}"   # name, id, phone

        names = list(self.clientMap.keys())
        self.clientCombo.configure(values=names if names else ["no clients"])

    def loadProducts(self):
        self.productMap = {}
        for row in self.productDb.getPro():
            self.productMap[f"{row[1]} - {row[2]}"] = row

        names = list(self.productMap.keys())
        self.productCombo.configure(values=names if names else ["no products"])