import customtkinter as ctk
from tkinter import ttk
from clientsScreen.clientDb import clientDb
from tkinter import ttk, messagebox


theme = ctk.ThemeManager.theme
accentColor = theme["CTkButton"]["fg_color"][1]
hoverColor = theme["CTkButton"]["hover_color"][1]
cardColor = theme["CTkFrame"]["top_fg_color"][1]
baseColor = theme["CTkFrame"]["fg_color"][1]
borderColor = theme["CTkEntry"]["border_color"][1]

class clientScreen(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent)

        self.db = clientDb()
        self.msgJob = None
        self.selectedId = None
        self.rowsById = {}


    #============= the parent frame config ==========
        self.columnconfigure(0, weight=0)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=0)
        self.rowconfigure(1, weight=1)

    #======= the header =========

        self.header = ctk.CTkFrame(self, fg_color="transparent")
        self.header.grid(row=0, column=0, columnspan=2, padx=15, pady=(15,5), sticky="ew")
        self.header.columnconfigure(0, weight=1)
        
        self.title = ctk.CTkLabel(self.header, text="Clients", text_color=accentColor,
                                 font=("Impact", 28, "bold"))
        self.title.grid(row=0, column=0, sticky="w")
        self.subtitle = ctk.CTkLabel(self.header, text="Manage your customers and their contact details",
                                     text_color=("gray40", "gray60"), font=("Segoe UI", 13))
        self.subtitle.grid(row=1, column=0, sticky="w")

        self.countChip = ctk.CTkFrame(self.header, corner_radius=20, fg_color=accentColor)
        self.countChip.grid(row=0, column=1, rowspan=2, sticky="e")
        self.countLabel = ctk.CTkLabel(self.countChip, text="0 clients", text_color="white", # will be modified dynamically
                                       font=("Segoe UI", 13, "bold"))
        self.countLabel.pack(padx=16, pady=6)

    #========= the left card =============
        self.cardform = ctk.CTkFrame(self, fg_color=cardColor, corner_radius=15)
        self.cardform.grid(row=1, column=0, padx=15, pady=15, sticky="ns")
        self.cardform.columnconfigure(0, weight=1)
        
        self.crdTitle = ctk.CTkLabel(self.cardform, text="Client Details", text_color=accentColor, font=("Segoe UI", 16, "bold"))
        self.crdTitle.grid(row=0, column=0, padx=15, pady=(18,4), sticky = 'w')

        ctk.CTkLabel(self.cardform, text="Name",
                     font=("Segoe UI", 12, "bold")).grid(row=1, column=0, padx=15, pady=(10, 2), sticky="w")
        self.nameEntry = ctk.CTkEntry(self.cardform, placeholder_text="ex: Ahmed Benali", width=280,
                                      height=36, fg_color="transparent", border_width=2)
        self.nameEntry.grid(row=2, column=0, padx=15, sticky="ew")

        ctk.CTkLabel(self.cardform, text="phone",
                    font=("Segoe UI", 12, "bold")).grid(row=3, column=0, padx=15, pady=(10, 2), sticky="w")
        self.phoneEntry = ctk.CTkEntry(self.cardform, placeholder_text="ex: 0612345678", width= 280,
                                       height=36, fg_color="transparent", border_width=2)
        self.phoneEntry.grid(row=4, column=0, padx=15, pady=(10, 2), sticky="ew")
        ctk.CTkLabel(self.cardform, text="Email",
                     font=("Segoe UI", 12, "bold")).grid(row=5, column=0, padx=15, pady=(10, 2), sticky="w")
        self.emailEntry = ctk.CTkEntry(self.cardform, placeholder_text="ex: ahmed@mail.com", width=280,
                                       height=36, fg_color="transparent", border_width=2)
        self.emailEntry.grid(row=6, column=0, padx=15, sticky="ew")

        ctk.CTkLabel(self.cardform, text="Address",
                     font=("Segoe UI", 12, "bold")).grid(row=7, column=0, padx=15, pady=(10, 2), sticky="w")
        self.addressEntry = ctk.CTkEntry(self.cardform, placeholder_text="ex: 12 Rue Hassan II, Tétouan",
                                         width=280, height=36, fg_color="transparent", border_width=2)
        self.addressEntry.grid(row=8, column=0, padx=15, sticky="ew")

                # ========= all the buttons =======
        self.addBtn = ctk.CTkButton(self.cardform, text="Add", height=38,
                                    font=ctk.CTkFont("monospace", 14, "bold"), command=self.addButton)
        self.addBtn.grid(row=9, column=0, padx=15, pady=(22, 6), sticky="ew")

        self.updateBtn = ctk.CTkButton(self.cardform, text="Update", height=38,
                                       fg_color="transparent", border_width=2,
                                       border_color=accentColor, hover_color=hoverColor,
                                       text_color=("gray10", "gray90"),
                                       font=ctk.CTkFont("monospace", 14, "bold"), command=self.updateBnt)
        self.updateBtn.grid(row=10, column=0, padx=15, pady=6, sticky="ew")

        self.deleteBtn = ctk.CTkButton(self.cardform, text="Delete", height=38,
                                       fg_color="#b03a2e", hover_color="#922b21",
                                       font=ctk.CTkFont("monospace", 14, "bold"), command=self.deleteBnt)
        self.deleteBtn.grid(row=11, column=0, padx=15, pady=6, sticky="ew")

        self.newBtn = ctk.CTkButton(self.cardform, text="New", height=32,
                                    fg_color="transparent", hover_color=("gray75", "gray30"),
                                    text_color=("gray30", "gray70"), command=self.clearEntry)
        self.newBtn.grid(row=12, column=0, padx=15, pady=(6, 18), sticky="ew")

        self.msgLabel = ctk.CTkLabel(self.cardform, text="", font=("Segoe UI", 12), text_color="green")
        self.msgLabel.grid(row=13, column=0, padx=15, pady=(6, 18), sticky="ew")

         # ====== table card  =========

        self.tableCard = ctk.CTkFrame(self, corner_radius=15)
        self.tableCard.grid(row=1, column=1, padx=15, pady=15, sticky="nsew")
        self.tableCard.columnconfigure(0, weight=1)
        self.tableCard.rowconfigure(0, weight=0)
        self.tableCard.rowconfigure(1, weight=1)

        self.searchBar = ctk.CTkFrame(self.tableCard, fg_color="transparent", corner_radius=15)
        self.searchBar.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 30), sticky="ew")
        self.searchBar.columnconfigure(0, weight=1)

        self.search = ctk.CTkEntry(self.searchBar, placeholder_text="search by name, phone or email ...",
                                   height=36, corner_radius=18, fg_color="transparent", border_width=2)
        self.search.grid(row=0, column=0, padx=(0, 8), sticky="ew")

        self.searchBtn = ctk.CTkButton(self.searchBar, text="Search", width=90, height=36,
                                       corner_radius=18, font=ctk.CTkFont("monospace", 14, "bold"),command=self.searchClients)
        self.searchBtn.grid(row=0, column=1, padx=(0, 8))

        self.resetBtn = ctk.CTkButton(self.searchBar, text="X", width=36, height=36, corner_radius=18,
                                      fg_color="transparent", border_width=2, border_color=borderColor,
                                      hover_color=("gray75", "gray30"), text_color=("gray10", "gray90"), command=self.resetSearch)
        self.resetBtn.grid(row=0, column=2)

                # ====== the table =========
        self.table = ttk.Treeview(self.tableCard,
                                  columns=("id", "nom", "telephone", "email", "adresse"),
                                  show="headings")
        self.table.heading("id", text="ID")
        self.table.heading("nom", text="Name")
        self.table.heading("telephone", text="Phone")
        self.table.heading("email", text="Email")
        self.table.heading("adresse", text="Address")
        self.table.column("id", width=50, anchor="center", stretch=False)
        self.table.column("nom", width=180)
        self.table.column("telephone", width=120, anchor="center")
        self.table.column("email", width=200)
        self.table.column("adresse", width=240)
        self.table.grid(row=1, column=0, padx=(15, 0), pady=(0, 15), sticky="nsew")

        self.scroll = ctk.CTkScrollbar(self.tableCard, command=self.table.yview)
        self.scroll.grid(row=1, column=1, padx=(0, 10), pady=(0, 15), sticky="ns")
        self.table.configure(yscrollcommand=self.scroll.set)

        # ====== zebra colores for tables rows =========
        self.table.tag_configure("even", background=baseColor)
        self.table.tag_configure("odd", background=cardColor)

        # ====== events & effects =========
        self.table.bind("<<TreeviewSelect>>", self.onSelected)

        # ----> calling the function :
        self.refreshTable()
        self.clientNumber()
        
        
    # =========> Allll the function  <===========
    def destroy(self):           #--> Cancel the pending message timer before the screen is removed (avoids tkinter errors).
            if self.msgJob:
                self.msgLabel.after_cancel(self.msgJob)
            super().destroy()

    #--------> refresh table and search <---------

    def refreshTable(self, keyword=""):
        for term in self.table.get_children():
            self.table.delete(term)

        clients = self.db.searchClients(keyword) if keyword else self.db.getClients()

        self.rowsById = {}
        for i, row in enumerate(clients):
            clean = tuple("" if v is None else str(v) for v in row)
            self.rowsById[row[0]] = clean
            self.table.insert("", "end", values=clean,
                              tags=("odd" if i % 2 else "even",))
    
    def resetSearch(self):
        self.search.delete(0, "end")
        self.refreshTable()

    #-------> add button ------
    def addButton(self):
        data= self.readEntry()
        if not data:
            return
        name, ph, em, add = data
        if self.db.addClient(name, ph, em, add):
            self.clearEntry()
            self.refreshTable()
            self.showSuccess("Client added successfully!")
            self.clientNumber()
        else:
            self.showSuccess("Failed to add client.", ok=False)

    def updateBnt(self):
        if not self.selectedId:
            self.showSuccess("Please select a client to update.", ok=False)
            return
        data = self.readEntry()
        if not data:
            return
        if self.db.updateClient(self.selectedId, *data):
            self.clearEntry()
            self.refreshTable()
            self.showSuccess("client updated successfully")
        else:
            self.showSuccess("Failed to update client.", ok=False)

    def deleteBnt(self):
        if not self.selectedId:
            self.showSuccess("Please select a client to delete.", ok=False)
            return
        
        if self.db.deleteClient(self.selectedId):
            self.clearEntry()
            self.refreshTable()
            self.clientNumber()
            self.showSuccess("client deleted successfully")
        else:
            self.showSuccess("Cannot delete: this client has orders.", ok=False)

    def searchClients(self):
        search_term = self.search.get().strip()
        if search_term:
            self.refreshTable(keyword=search_term)
        else:
            self.refreshTable()

    def clientNumber(self):
        number = self.db.getClients()
        if not number:
            self.countLabel.configure(text="0 clients")
        else:
            self.countLabel.configure(text=f"{len(number)} clients")


    # =======> function for hellping <=========

        #-----> clear the entrys <-----
    def clearEntry(self):
        self.nameEntry.delete(0, "end")
        self.phoneEntry.delete(0, "end")
        self.emailEntry.delete(0, "end")
        self.addressEntry.delete(0, "end")
        self.selectedId = None

    def readEntry(self):
        name = self.nameEntry.get().strip()
        if not name:
            self.showSuccess("Please enter a name.", ok=False)
            return None
        phone = self.phoneEntry.get().strip() or None
        email = self.emailEntry.get().strip() or None
        address = self.addressEntry.get().strip() or None
        return name, phone, email, address
    
    def showSuccess(self, text, ok=True):
        if self.msgJob:
            self.msgLabel.after_cancel(self.msgJob)
        self.msgLabel.configure(text=text, text_color="green" if ok else "red")
        self.msgJob = self.msgLabel.after(
                3000, lambda: self.msgLabel.configure(text="", text_color="gray50"))
        
    def onSelected(self, event):
        selected = self.table.selection()
        if not selected:
            return
        idClient = int(self.table.item(selected[0], "values")[0])
        row = self.rowsById[idClient]           

        self.clearEntry()
        self.selectedId = idClient
        self.nameEntry.insert(0, row[1])
        self.phoneEntry.insert(0, row[2])
        self.emailEntry.insert(0, row[3])
        self.addressEntry.insert(0, row[4])
            