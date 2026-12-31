import customtkinter as ctk
from tkinter import ttk
from tkinter import ttk, messagebox
from facturesScreen.fuctureDb import FactureDb

from datetime import date
from utils.dates import parseDate
from utils.search import makeSearchable

import os
from tkinter import ttk, messagebox, filedialog
from facturesScreen.invoicePdf import buildInvoicePdf


theme = ctk.ThemeManager.theme
accentColor = theme["CTkButton"]["fg_color"][1]
hoverColor = theme["CTkButton"]["hover_color"][1]
cardColor = theme["CTkFrame"]["top_fg_color"][1]
baseColor = theme["CTkFrame"]["fg_color"][1]
borderColor = theme["CTkEntry"]["border_color"][1]

# Database value: (Display text, color tag)
PAY_STATUS = {"non_paye": ("not paid", "unpaid"),
              "partiel":  ("partial",  "partial"),
              "paye":     ("paid",     "paid")}

# Database value: Display text
METHOD = {"especes": "Cash", "carte": "Credit card",
          "cheque": "Check",   "virement": "Bank transfer"}


# Display text to database value 
METHOD_TO_DB = {text: db for db, text in METHOD.items()}
PAY_TO_DB = {text: db for db, (text, tag) in PAY_STATUS.items()}


class factScreen(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color=baseColor)

        self.factureDb = FactureDb()
        self.selectedInvoiceId = None

        self.orderMap = {}
        self.currentSubtotal = 0.0

        # ============= Configure the parent frame ==========
        self.columnconfigure(0, weight=0)      # New invoice card
        self.columnconfigure(1, weight=1)      # Tables
        self.rowconfigure(0, weight=0)
        self.rowconfigure(1, weight=1)

        # ====== Header =========
        self.header = ctk.CTkFrame(self, fg_color="transparent")
        self.header.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 5), sticky="ew")
        self.header.columnconfigure(0, weight=1)

        self.title = ctk.CTkLabel(self.header, text="Invoices", text_color=accentColor,
                                  font=("Impact", 28, "bold"))
        self.title.grid(row=0, column=0, sticky="w")
        self.subtitle = ctk.CTkLabel(self.header, text="Generate invoices from orders and export them as PDF",
                                     text_color=("gray40", "gray60"), font=("Segoe UI", 13))
        self.subtitle.grid(row=1, column=0, sticky="w")

        self.totalChip = ctk.CTkFrame(self.header, corner_radius=20, fg_color=accentColor)
        self.totalChip.grid(row=0, column=1, rowspan=2, padx=(0, 8), sticky="e")
        self.totalLabel = ctk.CTkLabel(self.totalChip, text="4 invoices", text_color="white",
                                       font=("Segoe UI", 13, "bold"))
        self.totalLabel.pack(padx=16, pady=6)

        self.paidChip = ctk.CTkFrame(self.header, corner_radius=20, fg_color="#1e8449")
        self.paidChip.grid(row=0, column=2, rowspan=2, padx=(0, 8), sticky="e")
        self.paidLabel = ctk.CTkLabel(self.paidChip, text="2 paid", text_color="white",
                                      font=("Segoe UI", 13, "bold"))
        self.paidLabel.pack(padx=16, pady=6)

        self.unpaidChip = ctk.CTkFrame(self.header, corner_radius=20, fg_color="#b03a2e")
        self.unpaidChip.grid(row=0, column=3, rowspan=2, sticky="e")
        self.unpaidLabel = ctk.CTkLabel(self.unpaidChip, text="1 unpaid", text_color="white",
                                        font=("Segoe UI", 13, "bold"))
        self.unpaidLabel.pack(padx=16, pady=6)

        # ====== Form card (left): new invoice =========
        self.formCard = ctk.CTkScrollableFrame(self, width=320 ,fg_color=cardColor, corner_radius=15)
        self.formCard.grid(row=1, column=0, padx=(10, 5), pady=(5, 10), sticky="nsew")
        self.formCard._scrollbar.grid_forget()
        self.formCard.columnconfigure(0, weight=1)
        self.formCard.columnconfigure(1, weight=1)

        ctk.CTkLabel(self.formCard, text="New invoice",
                     font=("Segoe UI", 16, "bold")).grid(row=0, column=0, columnspan=2, padx=5,
                                                         pady=(18, 4), sticky="w")
        self.dateBox = ctk.CTkFrame(self.formCard, fg_color="transparent")
        self.dateBox.grid(row=1, column=0, columnspan=2, padx=0, pady=(18, 4), sticky="w")
        self.dateEntry = ctk.CTkEntry(self.dateBox, width=100, height=30,
                                      fg_color="transparent", border_width=2)
        self.dateEntry.grid(row=0, column=0, padx=(0, 5))
        ctk.CTkButton(self.dateBox, text="Today", width=55, height=30,
                      command=self.setToday).grid(row=0, column=1)
        self.setToday()

        ctk.CTkLabel(self.formCard, text="Order",
                     font=("Segoe UI", 12, "bold")).grid(row=2, column=0, columnspan=2,
                                                         padx=5, pady=(8, 2), sticky="w")
        self.orderCombo = ctk.CTkComboBox(self.formCard, values=[""],
                                          state="readonly", width=300, height=36, border_width=2,
                                          command=self.onOrderPick)
        self.orderCombo.set("Select an order")
        self.orderCombo.grid(row=3, column=0, columnspan=2, padx=5, sticky="ew")

        ctk.CTkLabel(self.formCard, text="Client",
                     font=("Segoe UI", 12, "bold")).grid(row=4, column=0, columnspan=2,
                                                         padx=5, pady=(10, 2), sticky="w")
        self.clientEntry = ctk.CTkEntry(self.formCard, placeholder_text="filled from the order",
                                        width=300, height=36, fg_color="transparent", border_width=2,
                                        state="disabled")
        self.clientEntry.grid(row=5, column=0, columnspan=2, padx=5, sticky="ew")

        ctk.CTkLabel(self.formCard, text="Discount(%)",
             font=("Segoe UI", 12, "bold")).grid(row=6, column=0, padx=(5, 4), pady=(10, 2), sticky="w")
        self.discountEntry = ctk.CTkEntry(self.formCard, placeholder_text="ex: 10", height=36,
                                  fg_color="transparent", border_width=2)
        self.discountEntry.grid(row=7, column=0, padx=(5, 4), sticky="ew")

        ctk.CTkLabel(self.formCard, text="Payment method",
             font=("Segoe UI", 12, "bold")).grid(row=6, column=1, padx=(4, 5), pady=(10, 2), sticky="w")
        self.methodCombo = ctk.CTkComboBox(self.formCard,
                                   values=["Cash", "Credit card", "Check", "Bank transfer"],
                                   state="readonly", height=36, border_width=2)
        self.methodCombo.set("Cash")
        self.methodCombo.grid(row=7, column=1, padx=(4, 5), sticky="ew")

        ctk.CTkLabel(self.formCard, text="Amount received (DH)",
             font=("Segoe UI", 12, "bold")).grid(row=8, column=0, columnspan=2,
                                                 padx=5, pady=(10, 2), sticky="w")
        self.amountEntry = ctk.CTkEntry(self.formCard, placeholder_text="0 = not paid",
                                height=36, fg_color="transparent", border_width=2)
        self.amountEntry.grid(row=9, column=0, padx=(5, 4), sticky="ew")
        ctk.CTkButton(self.formCard, text="Full", height=36,
              command=self.fillFullAmount).grid(row=9, column=1, padx=(4, 5), sticky="ew")
        # ---- Summary ----
        self.summaryBox = ctk.CTkFrame(self.formCard, corner_radius=10)
        self.summaryBox.grid(row=10, column=0, columnspan=2, padx=5, pady=(16, 4), sticky="ew")
        self.summaryBox.columnconfigure(0, weight=1)
        self.summaryBox.columnconfigure(1, weight=0)

        self.balanceLabel = ctk.CTkLabel(self.summaryBox, text="", font=("Segoe UI", 12, "bold"))
        self.balanceLabel.grid(row=6, column=0, columnspan=2, padx=12, pady=(2, 10))

        ctk.CTkLabel(self.summaryBox, text="Subtotal",
                     font=("Segoe UI", 12)).grid(row=0, column=0, padx=12, pady=(10, 2), sticky="w")
        self.subtotalLabel = ctk.CTkLabel(self.summaryBox, text="266.00 DH", font=("Segoe UI", 12))
        self.subtotalLabel.grid(row=0, column=1, padx=12, pady=(10, 2), sticky="e")

        #-------------------------------------
        ctk.CTkLabel(self.summaryBox, text="Invoice no.",
                     font=("Segoe UI", 12)).grid(row=3, column=0, padx=12, pady=(6, 2), sticky="w")
        self.numberLabel = ctk.CTkLabel(self.summaryBox, text="FAC-2026-0005", font=("Segoe UI", 12))
        self.numberLabel.grid(row=3, column=1, padx=12, pady=(6, 2), sticky="e")

        ctk.CTkLabel(self.summaryBox, text="Date",
                     font=("Segoe UI", 12)).grid(row=4, column=0, padx=12, pady=(2, 10), sticky="w")
        self.dateLabel = ctk.CTkLabel(self.summaryBox, text="2026-12-14", font=("Segoe UI", 12))
        self.dateLabel.grid(row=4, column=1, padx=12, pady=(2, 10), sticky="e")
        #-------------------------------------

        ctk.CTkLabel(self.summaryBox, text="Discount",
                     font=("Segoe UI", 12)).grid(row=1, column=0, padx=12, pady=2, sticky="w")
        self.discountLabel = ctk.CTkLabel(self.summaryBox, text="- 26.60 DH", font=("Segoe UI", 12))
        self.discountLabel.grid(row=1, column=1, padx=12, pady=2, sticky="e")

        ctk.CTkLabel(self.summaryBox, text="Total",
                     font=("Segoe UI", 15, "bold")).grid(row=2, column=0, padx=12, pady=(2, 10), sticky="w")
        self.finalTotalLabel = ctk.CTkLabel(self.summaryBox, text="239.40 DH",
                                            font=("Segoe UI", 15, "bold"), text_color=accentColor)
        self.finalTotalLabel.grid(row=2, column=1, padx=12, pady=(2, 10), sticky="e")

        # ========= All the buttons =======
        self.generateBtn = ctk.CTkButton(self.formCard, text="Generate invoice", height=38,
                                         font=ctk.CTkFont("monospace", 14, "bold") , command=self.generateInvoice)
        self.generateBtn.grid(row=11, column=0, columnspan=2, padx=15, pady=(12, 6), sticky="ew")

        self.exportBtn = ctk.CTkButton(self.formCard, text="Export PDF", height=38,
                                       fg_color="transparent", border_width=2,
                                       border_color=accentColor, hover_color=hoverColor,
                                       text_color=("gray10", "gray90"),
                                       font=ctk.CTkFont("monospace", 14, "bold"), command=self.exportPdf)
        self.exportBtn.grid(row=12, column=0, columnspan=2, padx=15, pady=6, sticky="ew")

        self.newBtn = ctk.CTkButton(self.formCard, text="New", height=32,
                                    fg_color="transparent", hover_color=("gray75", "gray30"),
                                    text_color=("gray30", "gray70"), command=self.clearForm)
        self.newBtn.grid(row=13, column=0, columnspan=2, padx=15, pady=(6, 15), sticky="ew")

        # ====== Right side =========
        self.rightSide = ctk.CTkFrame(self, fg_color="transparent")
        self.rightSide.grid(row=1, column=1, padx=(5, 10), pady=(5, 10), sticky="nsew")
        self.rightSide.columnconfigure(0, weight=1)
        self.rightSide.rowconfigure(0, weight=1)
        self.rightSide.rowconfigure(1, weight=1)

        # ---- Invoice table ----
        self.invoicesCard = ctk.CTkFrame(self.rightSide, corner_radius=15)
        self.invoicesCard.grid(row=0, column=0, pady=(0, 5), sticky="nsew")
        self.invoicesCard.columnconfigure(0, weight=1)
        self.invoicesCard.rowconfigure(1, weight=1)

        self.invoicesBar = ctk.CTkFrame(self.invoicesCard, fg_color="transparent")
        self.invoicesBar.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 8), sticky="ew")
        self.invoicesBar.columnconfigure(0, weight=1)

        ctk.CTkLabel(self.invoicesBar, text="All invoices",
                     font=("Segoe UI", 16, "bold")).grid(row=0, column=0, sticky="w")
        self.invoiceSearch = ctk.CTkEntry(self.invoicesBar, placeholder_text="search by number or client ...",
                                          width=240, height=34, corner_radius=17,
                                          fg_color="transparent", border_width=2)
        self.invoiceSearch.grid(row=0, column=1, padx=(8, 0))
        self.payFilter = ctk.CTkComboBox(self.invoicesBar,
                                         values=["All"] + list(PAY_TO_DB.keys()),
                                         state="readonly", width=140, height=34, border_width=2)
        self.payFilter.set("All")
        self.payFilter.grid(row=0, column=2, padx=(8, 0))

        self.invoicesTable = ttk.Treeview(self.invoicesCard,
                                          columns=("number", "date", "order", "client", "total", "method", "status"),
                                          show="headings", height=5)
        self.invoicesTable.heading("number", text="Number")
        self.invoicesTable.heading("date", text="Date")
        self.invoicesTable.heading("order", text="Order")
        self.invoicesTable.heading("client", text="Client")
        self.invoicesTable.heading("total", text="Total")
        self.invoicesTable.heading("method", text="Method")
        self.invoicesTable.heading("status", text="Payment")
        self.invoicesTable.column("number", width=120)
        self.invoicesTable.column("date", width=95, anchor="center")
        self.invoicesTable.column("order", width=60, anchor="center")
        self.invoicesTable.column("client", width=170)
        self.invoicesTable.column("total", width=90, anchor="center")
        self.invoicesTable.column("method", width=110, anchor="center")
        self.invoicesTable.column("status", width=90, anchor="center")
        self.invoicesTable.grid(row=1, column=0, padx=(15, 0), pady=(0, 15), sticky="nsew")

        self.invoicesScroll = ctk.CTkScrollbar(self.invoicesCard, command=self.invoicesTable.yview)
        self.invoicesScroll.grid(row=1, column=1, padx=(0, 10), pady=(0, 15), sticky="ns")
        self.invoicesTable.configure(yscrollcommand=self.invoicesScroll.set)

        # ---- Invoice details ----
        self.detailCard = ctk.CTkFrame(self.rightSide, corner_radius=15)
        self.detailCard.grid(row=1, column=0, pady=(5, 0), sticky="nsew")
        self.detailCard.columnconfigure(0, weight=1)
        self.detailCard.rowconfigure(1, weight=1)

        self.detailBar = ctk.CTkFrame(self.detailCard, fg_color="transparent")
        self.detailBar.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 8), sticky="ew")
        self.detailBar.columnconfigure(0, weight=1)

        self.detailTitle = ctk.CTkLabel(self.detailBar, text="Invoice details",
                                        font=("Segoe UI", 16, "bold"))
        self.detailTitle.grid(row=0, column=0, sticky="w")

        self.payEntry = ctk.CTkEntry(self.detailBar, placeholder_text="amount (DH)", width=120,
                                     height=34, fg_color="transparent", border_width=2)
        self.payEntry.grid(row=0, column=1, padx=(8, 0))
        self.payBtn = ctk.CTkButton(self.detailBar, text="Add payment", width=130, height=34,
                                    font=ctk.CTkFont("monospace", 14, "bold"),
                                    command=self.addPayment)
        self.payBtn.grid(row=0, column=2, padx=(8, 0))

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

        # ====== Row colors (zebra + payment status) =========
        for table in (self.invoicesTable, self.detailTable):
            table.tag_configure("even", background=baseColor)
            table.tag_configure("odd", background=cardColor)
        self.invoicesTable.tag_configure("paid", foreground="#2ecc71")
        self.invoicesTable.tag_configure("partial", foreground="#f39c12")
        self.invoicesTable.tag_configure("unpaid", foreground="#e74c3c")



    #--------------> Calling the functions <------------

        self.invoicesTable.bind("<<TreeviewSelect>>", self.onInvoiceSelect)

        self.invoiceSearch.bind("<KeyRelease>", lambda event: self.refreshInvoices())
        self.payFilter.configure(command=lambda choice: self.refreshInvoices())

        self.currentTotal = 0.0
        self.invoiceRows = {}
        self.amountEntry.bind("<KeyRelease>", self.refreshSummary)
        self.methodCombo.configure(command=self.refreshSummary)

        self.loadBillableOrders()
        self.refreshInvoices()

        # search the orders by client name, order number or date
        makeSearchable(self.orderCombo,
                       lambda: {shown: f"{shown} {row[3]}" for shown, row in self.orderMap.items()},
                       "Select an order",
                       onPick=self.onOrderPick)
        
        self.discountEntry.bind("<KeyRelease>", self.refreshSummary)



    #---------------------------> All the functions below <--------------------------------------   

    # --> Clear the form new button 

    def clearForm(self):
        self.discountEntry.delete(0, "end")
        self.discountEntry.configure(border_color=borderColor)
        self.amountEntry.delete(0, "end")
        self.methodCombo.set("Cash")
        self.setToday()
        self.loadBillableOrders()

    def setToday(self):
        self.dateEntry.delete(0, "end")
        self.dateEntry.insert(0, date.today().isoformat())

          #-------------------->>>>> Helper functions

    def refreshInvoices(self):
        self.selectedInvoiceId = None
        self.invoicesTable.delete(*self.invoicesTable.get_children())
        self.detailTable.delete(*self.detailTable.get_children())
        self.detailTitle.configure(text="Invoice details")

        keyword = self.invoiceSearch.get().strip().lower()
        wanted = PAY_TO_DB.get(self.payFilter.get())           # None if "All"

        invoices = self.factureDb.getInvoices()
        self.invoiceRows = {row[0]: row for row in invoices}
        paid = unpaid = 0
        shown = 0

        for row in invoices:
            statusText, tag = PAY_STATUS.get(row[7], (str(row[7]), ""))

            # Chips count all invoices, before filtering
            if tag == "paid":
                paid += 1
            elif tag == "unpaid":
                unpaid += 1

            # Filter
            if keyword and keyword not in f"{row[1]} {row[4] or ''}".lower():
                continue
            if wanted and row[7] != wanted:
                continue

            zebra = "odd" if shown % 2 else "even"
            shown += 1

            self.invoicesTable.insert("", "end", iid=str(row[0]),
                                      values=(row[1], str(row[2]), f"#{row[3]}", row[4] or "",
                                              f"{float(row[5]):.2f}",
                                              METHOD.get(row[6], row[6]), statusText),
                                      tags=(zebra, tag) if tag else (zebra,))

        self.totalLabel.configure(text=f"{len(invoices)} invoices")
        self.paidLabel.configure(text=f"{paid} paid")
        self.unpaidLabel.configure(text=f"{unpaid} unpaid")

    def onInvoiceSelect(self, event):
        selection = self.invoicesTable.selection()
        if not selection:
            return
        self.selectedInvoiceId = int(selection[0])          # iid = id_facture
        self.refreshDetails()

    def refreshDetails(self):
        self.detailTable.delete(*self.detailTable.get_children())

        if self.selectedInvoiceId is None:
            row = self.invoiceRows[self.selectedInvoiceId]
            self.detailTitle.configure(
            text=f"{number} | paid {float(row[8]):.2f} / {float(row[5]):.2f} DH")
            return

        number = self.invoicesTable.item(str(self.selectedInvoiceId), "values")[0]
        self.detailTitle.configure(text=f"Invoice details - {number}")

        for i, row in enumerate(self.factureDb.getInvoiceLines(self.selectedInvoiceId)):
            self.detailTable.insert("", "end",
                                    values=(row[0] or "", row[1],
                                            f"{float(row[2]):.2f}", f"{float(row[3]):.2f}"),
                                    tags=("odd" if i % 2 else "even",))
            

        # --> Loads orders that can be invoiced
    def loadBillableOrders(self):
        self.orderMap = {}
        for row in self.factureDb.getBillableOrders():
            self.orderMap[f"#{row[0]} - {row[1] or 'Unknown client'}"] = row

        names = list(self.orderMap.keys())
        self.orderCombo.configure(values=names if names else ["no orders to invoice"])
        self.orderCombo.set("Select an order")

        self.currentSubtotal = 0.0
        self.setClientText("")
        self.showSummary()

        # --> Runs when the user selects an order
    def onOrderPick(self, choice):
        order = self.orderMap.get(choice)
        if order is None:
            self.currentSubtotal = 0.0
            self.setClientText("")
        else:
            self.currentSubtotal = float(order[2])
            self.setClientText(order[1] or "")
        self.showSummary()
 

    #--> The field is disabled, so unlock it briefly to insert text

    def setClientText(self, text):
        self.clientEntry.configure(state="normal")
        self.clientEntry.delete(0, "end")
        self.clientEntry.insert(0, text)
        self.clientEntry.configure(state="disabled")

    #--> Calculates and shows the summary (discount as a percentage)
    def showSummary(self, discountPercent=0.0):
        discount = round(self.currentSubtotal * discountPercent / 100, 2)
        final = round(self.currentSubtotal - discount, 2)
        self.subtotalLabel.configure(text=f"{self.currentSubtotal:.2f} DH")
        self.discountLabel.configure(text=f"- {discount:.2f} DH")
        self.finalTotalLabel.configure(text=f"{final:.2f} DH")
        self.currentTotal = final
        self.showBalance()

        # Reads the discount rate, and returns None if it is not valid
    def readDiscount(self):
        text = self.discountEntry.get().strip().replace(",", ".")
        if not text:
            return 0.0                      # Empty field = no discount
        try:
            value = float(text)
        except ValueError:
            return None                     # Letters or invalid text
        if value < 0 or value > 100:
            return None                     # Out of range
        return value
    
    # Reads the discount and updates the summary
    def refreshSummary(self, event=None):
        percent = self.readDiscount()
        if percent is None:
            self.discountEntry.configure(border_color="#e74c3c")     # Red border
            percent = 0.0
        else:
            self.discountEntry.configure(border_color=borderColor)   # Normal border
        self.showSummary(percent)

    def generateInvoice(self):
        order = self.orderMap.get(self.orderCombo.get())
        percent = self.readDiscount()
        paid = self.readAmount(self.amountEntry)
        invoiceDate = parseDate(self.dateEntry.get())

        if order is None:
            messagebox.showwarning("Attention", "Select an order to invoice.")
            return
        if percent is None or paid is None or invoiceDate is None:
            messagebox.showwarning("Attention", "Check the discount, the amount and the date.")
            return

        method = METHOD_TO_DB[self.methodCombo.get()]
        if method != "especes" and paid > self.currentTotal:
            messagebox.showwarning("Attention", "Only cash can exceed the total.")
            return

        # the change is given back, so only the invoice amount is stored
        ok, result = self.factureDb.createInvoice(order[0], percent, method,
                                                  min(paid, self.currentTotal), invoiceDate)
        if ok:
            idFacture, number = result
            self.clearForm()
            self.refreshInvoices()
            self.reselectInvoice(idFacture)
            messagebox.showinfo("Success", f"Invoice {number} created.")
        else:
            messagebox.showerror("Error", result)

    # Reselect the newly created invoice in the table
    def reselectInvoice(self, idFacture):
        iid = str(idFacture)
        if self.invoicesTable.exists(iid):
            self.invoicesTable.selection_set(iid)
            self.invoicesTable.see(iid)

#===========================>> pdf function <<===============================
    def exportPdf(self):
        if self.selectedInvoiceId is None:
            messagebox.showwarning("Attention", "Select an invoice to export.")
            return

        data = self.factureDb.getInvoiceData(self.selectedInvoiceId)
        if data is None:
            messagebox.showerror("Error", "Could not load the invoice data.")
            return
        lines = self.factureDb.getInvoiceLines(self.selectedInvoiceId)

        path = filedialog.asksaveasfilename(defaultextension=".pdf",
                                            initialfile=f"{data['number']}.pdf",
                                            filetypes=[("PDF files", "*.pdf")])
        if not path:                       # User canceled the window
            return

        try:
            buildInvoicePdf(path, data, lines)
        except Exception as e:
            print(f"Error occurred while building the PDF: {e}")
            messagebox.showerror("Error", "Could not create the PDF (is the file open?).")
            return

        messagebox.showinfo("Success", f"Invoice exported:\n{path}")
        try:
            os.startfile(path)             # Opens the file (Windows)
        except Exception:
            pass

    def readAmount(self, entry):
        """Return the typed amount, 0 if empty, None if invalid."""
        text = entry.get().strip().replace(",", ".")
        if not text:
            return 0.0
        try:
            value = round(float(text), 2)
        except ValueError:
            return None
        return value if value >= 0 else None

    def fillFullAmount(self):
        self.amountEntry.delete(0, "end")
        self.amountEntry.insert(0, f"{self.currentTotal:.2f}")
        self.showBalance()

    def showBalance(self):
        paid = self.readAmount(self.amountEntry)
        if paid is None:
            self.balanceLabel.configure(text="Invalid amount", text_color="#e74c3c")
            return
        difference = round(paid - self.currentTotal, 2)
        cash = self.methodCombo.get() == "Cash"
        if self.currentTotal <= 0:
            text, color = "", "#9aa0a6"
        elif difference > 0:
            text = f"Change: {difference:.2f} DH" if cash else "Amount is higher than the total"
            color = "#2ecc71" if cash else "#e74c3c"
        elif difference == 0:
            text, color = "Paid in full", "#2ecc71"
        else:
            text, color = f"Remaining: {-difference:.2f} DH", "#f39c12"
        self.balanceLabel.configure(text=text, text_color=color)

    def addPayment(self):
        if self.selectedInvoiceId is None:
            messagebox.showwarning("Attention", "Select an invoice first.")
            return
        amount = self.readAmount(self.payEntry)
        if not amount:
            messagebox.showwarning("Attention", "Enter a valid amount.")
            return

        idFacture = self.selectedInvoiceId
        ok, message = self.factureDb.addPayment(idFacture, amount)
        if ok:
            self.payEntry.delete(0, "end")
            self.refreshInvoices()
            self.reselectInvoice(idFacture)
        else:
            messagebox.showerror("Error", message)