import customtkinter as ctk
from tkinter import ttk, messagebox
from utils.search import makeSearchable

from stockScreen.stockDb import StockDb

theme = ctk.ThemeManager.theme
accentColor = theme["CTkButton"]["fg_color"][1]
hoverColor = theme["CTkButton"]["hover_color"][1]
cardColor = theme["CTkFrame"]["top_fg_color"][1]
baseColor = theme["CTkFrame"]["fg_color"][1]
borderColor = theme["CTkEntry"]["border_color"][1]

class StockScreen(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color=baseColor)

        #-------- the out needs and the Useful varibels -------
        self.stockDb = StockDb()
        self.productMap = {}

        # ============= the parent frame confugire ==========
        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=0)
        self.rowconfigure(1, weight=1)

        #--- the top frams ---

        self.header = ctk.CTkFrame(self, fg_color="transparent")
        self.header.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 5), sticky="ew")
        self.header.columnconfigure(0, weight=1)

        self.titel = ctk.CTkLabel(self.header, text="Stock", text_color=accentColor,
                                  font=("Impact", 28, "bold"))
        self.titel.grid(row=0, column=0, sticky="w")
        self.subtitel = ctk.CTkLabel(self.header, text="Stock inflows, outflows, and quantity tracking", text_color=("gray40", "gray60"),
                                     font=("Segoe UI", 13))
        self.subtitel.grid(row=1, column=0, sticky="w")


        self.totalChip = ctk.CTkFrame(self.header, corner_radius=20, fg_color=accentColor)
        self.totalChip.grid(row=0, column=1, rowspan=2, padx=(0, 8), sticky="e")
        self.totalLabel = ctk.CTkLabel(self.totalChip, text="0 products", text_color="white",
                                       font=("Segoe UI", 13, "bold"))
        self.totalLabel.pack(padx=16, pady=6)

        self.lowChip = ctk.CTkFrame(self.header, corner_radius=20, fg_color="#d68910")
        self.lowChip.grid(row=0, column=2, rowspan=2, padx=(0, 8), sticky="e")
        self.lowLabel = ctk.CTkLabel(self.lowChip, text="0 under threshold", text_color="white",
                                     font=("Segoe UI", 13, "bold"))
        self.lowLabel.pack(padx=16, pady=6)

        self.outChip = ctk.CTkFrame(self.header, corner_radius=20, fg_color="#b03a2e")
        self.outChip.grid(row=0, column=3, rowspan=2, sticky="e")
        self.outLabel = ctk.CTkLabel(self.outChip, text="0 out of stock", text_color="white",
                                     font=("Segoe UI", 13, "bold"))
        self.outLabel.pack(padx=16, pady=6)
        
        #======= form card left side =========
        self.formCard = ctk.CTkFrame(self, fg_color=cardColor, corner_radius=15)
        self.formCard.grid(row = 1, column = 0, padx = (10, 5), pady = (5, 10), sticky = "ns")
        self.formCard.columnconfigure(0, weight=1)
        ctk.CTkLabel(self.formCard, text="new movement",
                     font=("Segoe UI", 16, "bold")).grid(row=0, column=0, padx=15, pady=(18, 4), sticky="w")
        ctk.CTkLabel(self.formCard, text="Product",
                     font=("Segoe UI", 12, "bold")).grid(row=1, column=0, padx=15, pady=(10, 4), sticky="w")
        
        # ---> the ComboBox
        self.productcombo = ctk.CTkComboBox(self.formCard, values=[""],
                                            state="readonly", width=260, height=36, border_width=2)
        self.productcombo.set("Select a product")
        self.productcombo.grid(row=2, column=0, padx=15, sticky="w")

        ctk.CTkLabel(self.formCard, text="Movement type",
                     font=("Segoe UI", 12, "bold")).grid(row=3, column=0, padx=15, pady=(10, 4), sticky="w")
        self.typeSwitch = ctk.CTkSegmentedButton(self.formCard, values=["In", "Out"], width=260, height=36, border_width=2)
        self.typeSwitch.set("In")
        self.typeSwitch.grid(row=4, column=0, padx=15, pady=(4,10), sticky="ew")

        ctk.CTkLabel(self.formCard, text="Quantity", fg_color="transparent",
                     font=("Segoe UI", 12, "bold")).grid(row=5, column=0, padx=15, pady=(10,4), sticky="w")
        self.quantityEntry = ctk.CTkEntry(self.formCard, placeholder_text="ex: 20",width=260, height=36, border_width=2)  # ++++> quantity Entry <+++++
        self.quantityEntry.grid(row=6, column=0, padx=15, pady=(4,10), sticky="ew")
        ctk.CTkLabel(self.formCard, text="motif", 
                     font=("Segoe UI", 12, "bold")).grid(row=7, column=0, padx=15, pady=(10,4), sticky="w")
        self.motifEntry= ctk.CTkEntry(self.formCard, width=260, placeholder_text="ex: Stock adjustment",fg_color="transparent", height=36, border_width=2)
        self.motifEntry.grid(row=8, column=0, padx=15, pady=(4,10), sticky="ew")

        self.saveBtn = ctk.CTkButton(self.formCard, text="Save", width=260, height=36, border_width=2) #+++++> save button with command <+++++
        self.saveBtn.grid(row=9, column=0, padx=15, pady=(10, 10), sticky="ew")
        self.newBnt = ctk.CTkButton(self.formCard, text="New", width=260, height=36, border_width=2) #+++++> the new button with command <+++++
        self.newBnt.grid(row=10, column=0, padx=15, pady=(4, 10), sticky="ew")

   #=================  the right side   ===================
        self.rightSide = ctk.CTkFrame(self, fg_color="transparent")
        self.rightSide.grid(row=1, column=1, padx=(5, 10), pady=(5, 10), sticky="nsew")
        self.rightSide.columnconfigure(0, weight=1)
        self.rightSide.rowconfigure(0, weight=1)
        self.rightSide.rowconfigure(1, weight=1)

        #----> table of the offered quantities <------
        self.stockCard = ctk.CTkFrame(self.rightSide, corner_radius=15)
        self.stockCard.grid(row=0, column=0, pady=(0, 5), sticky="nsew")
        self.stockCard.columnconfigure(0, weight=1)
        self.stockCard.rowconfigure(1, weight=1)

        self.stockBar = ctk.CTkFrame(self.stockCard, fg_color="transparent")
        self.stockBar.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 8), sticky="ew")
        self.stockBar.columnconfigure(0, weight=1)

        ctk.CTkLabel(self.stockBar, text="Offered Quantities", 
                     font=("Segoe UI", 16, "bold")).grid(row=0, column=0, sticky="w")
        self.stockSearch = ctk.CTkEntry(self.stockBar, placeholder_text="search a product ...",
                                        width=220, height=34, corner_radius=17,
                                        fg_color="transparent", border_width=2)
        self.stockSearch.grid(row=0, column=1, padx=(8, 0))

        self.stockFilter = ctk.CTkComboBox(self.stockBar, values=["All", "out stock", "low stock"],
                                           state="readonly", width=140, height=34, border_width=2)
        self.stockFilter.set("All")
        self.stockFilter.grid(row=0, column=2, padx=(8, 0))

        self.stockTable = ttk.Treeview(self.stockCard, 
                                        columns=("reference", "designation", "Quantity", "Threshold", "etat"),
                                        show="headings", height=5)
        self.stockTable.heading("reference", text="reference")
        self.stockTable.heading("designation", text="designation")
        self.stockTable.heading("Quantity", text="Quantity")
        self.stockTable.heading("Threshold", text="Threshold")
        self.stockTable.heading("etat", text="etat")
        self.stockTable.column("reference", width=100)
        self.stockTable.column("designation", width=220)
        self.stockTable.column("Quantity", width=90, anchor="center")
        self.stockTable.column("Threshold", width=90, anchor="center")
        self.stockTable.column("etat", width=130, anchor="center")
        self.stockTable.grid(row=1, column=0, padx=15, pady=(0, 15), sticky="nsew")
        
        self.stockScroll = ctk.CTkScrollbar(self.stockCard, command=self.stockTable.yview)
        self.stockScroll.grid(row=1, column=1, padx=(0, 10), pady=(0, 15), sticky="ns")
        self.stockTable.configure(yscrollcommand=self.stockScroll.set)

                # -------> movment table  <------
        self.moveCard = ctk.CTkFrame(self.rightSide, corner_radius=15)
        self.moveCard.grid(row=1, column=0, pady=(5, 0), sticky="nsew")
        self.moveCard.columnconfigure(0, weight=1)
        self.moveCard.rowconfigure(1, weight=1)

        self.moveBar = ctk.CTkFrame(self.moveCard, fg_color="transparent")
        self.moveBar.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 8), sticky="ew")
        self.moveBar.columnconfigure(0, weight=1)

        ctk.CTkLabel(self.moveBar, text=" the hestorique movment",
                     font=("Segoe UI", 16, "bold")).grid(row=0, column=0, sticky="w")
        self.moveFilter = ctk.CTkComboBox(self.moveBar, values=["All", "In", "Out"],
                                          state="readonly", width=140, height=34, border_width=2)
        self.moveFilter.set("All")
        self.moveFilter.grid(row=0, column=1)

        self.moveTable = ttk.Treeview(self.moveCard,
                                      columns=("id", "product", "date", "type", "quantity", "reason"),
                                      show="headings", height=5)
        self.moveTable.heading("id", text="ID")
        self.moveTable.heading("product", text="Product")
        self.moveTable.heading("date", text="Date")
        self.moveTable.heading("type", text="Type")
        self.moveTable.heading("quantity", text="Quantity")
        self.moveTable.heading("reason", text="Reason")
        self.moveTable.column("id", width=50, anchor="center", stretch=False)
        self.moveTable.column("product", width=200)
        self.moveTable.column("date", width=140, anchor="center")
        self.moveTable.column("type", width=90, anchor="center")
        self.moveTable.column("quantity", width=80, anchor="center")
        self.moveTable.column("reason", width=200)
        self.moveTable.grid(row=1, column=0, padx=(15, 0), pady=(0, 15), sticky="nsew")
        
        # --------------> the table colors ----------
        self.moveScroll = ctk.CTkScrollbar(self.moveCard, command=self.moveTable.yview)
        self.moveScroll.grid(row=1, column=1, padx=(0, 10), pady=(0, 15), sticky="ns")
        self.moveTable.configure(yscrollcommand=self.moveScroll.set)

        for table in (self.stockTable, self.moveTable):
            table.tag_configure("even", background=baseColor)
            table.tag_configure("odd", background=cardColor)
        self.stockTable.tag_configure("low", foreground="#f39c12")
        self.stockTable.tag_configure("out", foreground="#e74c3c")
        self.moveTable.tag_configure("entree", foreground="#2ecc71")
        self.moveTable.tag_configure("sortie", foreground="#e74c3c")

        #---------> calling the functions <--------------
        self.saveBtn.configure(command=self.saveMovement)
        self.newBnt.configure(command=self.clearForm)

        self.stockSearch.bind("<KeyRelease>", lambda event: self.refreshStock())
        self.stockFilter.configure(command=lambda choice: self.refreshStock())
        self.moveFilter.configure(command=lambda choice: self.refreshMovements())

        self.loadProducts()
        self.refreshStock()
        self.refreshMovements()
        makeSearchable(self.productcombo, lambda: {k: k for k in self.productMap},
                       "Select a product")


    def stockStatus(self, quantity, threshold):
        if quantity <= 0:
            return "out"
        if quantity <= threshold:
            return "low"
        return ""
    
    
    def refreshStock(self):
        self.stockTable.delete(*self.stockTable.get_children())

        keyword = self.stockSearch.get().strip().lower()
        wanted = {"All": None, "out stock": "out", "low stock": "low"}[self.stockFilter.get()]

        stateText = {"out": "Out of stock", "low": "Low stock", "": "OK"}
        total = low = out = 0
        shown = 0

        for row in self.stockDb.getStock():
            status = self.stockStatus(row[3], row[4])     # quantite, seuil

            total += 1
            if status == "low":
                low += 1
            elif status == "out":
                out += 1

            if keyword and keyword not in f"{row[1]} {row[2]}".lower():
                continue
            if wanted and status != wanted:
                continue

            zebra = "odd" if shown % 2 else "even"
            shown += 1

            self.stockTable.insert("", "end",
                                   values=(row[1], row[2], row[3], row[4], stateText[status]),
                                   tags=(zebra, status) if status else (zebra,))

        self.totalLabel.configure(text=f"{total} products")
        self.lowLabel.configure(text=f"{low} under threshold")
        self.outLabel.configure(text=f"{out} out of stock")
    
    def refreshMovements(self):
        self.moveTable.delete(*self.moveTable.get_children())

        wanted = {"All": None, "In": "entree", "Out": "sortie"}[self.moveFilter.get()]

        typeMap = {"entree": ("In", "entree"),
                   "sortie": ("Out", "sortie"),
                   "ajustement": ("Adjust", "")}

        shown = 0
        for row in self.stockDb.getMovements():
            if wanted and row[3] != wanted:
                continue

            zebra = "odd" if shown % 2 else "even"
            shown += 1

            typeText, typeTag = typeMap.get(row[3], (str(row[3]), ""))

            self.moveTable.insert("", "end",
                                  values=(row[0], row[1] or "", str(row[2]), typeText,
                                          row[4], row[5] or ""),
                                  tags=(zebra, typeTag) if typeTag else (zebra,))
            

        # -----  to refrech the add forme clear it -----
    def clearForm(self):
        self.productcombo.set("Select a product")
        self.typeSwitch.set("In")
        self.quantityEntry.delete(0, "end")
        self.motifEntry.delete(0, "end")

    def loadProducts(self):
        self.productMap = {}
        for row in self.stockDb.getStock():
            self.productMap[f"{row[1]} - {row[2]}"] = row[0]

        names = list(self.productMap.keys())
        self.productcombo.configure(values=names if names else ["no products"])

    def saveMovement(self):
        # 1) read
        idProduit = self.productMap.get(self.productcombo.get())
        typeMouvement = {"In": "entree", "Out": "sortie"}[self.typeSwitch.get()]
        motif = self.motifEntry.get().strip()

        # 2) validate
        if idProduit is None:
            messagebox.showwarning("Attention", "Select a product.")
            return

        try:
            quantite = int(self.quantityEntry.get())
        except ValueError:
            messagebox.showwarning("Attention", "Quantity must be a whole number.")
            return

        if quantite <= 0:
            messagebox.showwarning("Attention", "Quantity must be greater than 0.")
            return

        # 3) save
                
        ok, message = self.stockDb.addMovement(idProduit, typeMouvement, quantite, motif)
        if ok:
            # 4) update
            self.clearForm()
            self.refreshStock()
            self.refreshMovements()
        else:
            messagebox.showerror("Error", message)