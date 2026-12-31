import queue
import threading

import customtkinter as ctk

from utils.exporters import exportTxt

from analysisScreen.aiClient import LANGUAGES, askAI, buildPrompt
from analysisScreen.analysisDb import AnalysisDb
from analysisScreen.insights import buildInsights, insightsToText

# Colors from the theme (dark mode, index 1)
theme = ctk.ThemeManager.theme
accentColor = theme["CTkButton"]["fg_color"][1]
hoverColor = theme["CTkButton"]["hover_color"][1]
cardColor = theme["CTkFrame"]["top_fg_color"][1]
baseColor = theme["CTkFrame"]["fg_color"][1]

PERIODS = {"Last 7 days": 7, "Last 30 days": 30, "Last 60 days": 60,
           "Last 90 days": 90, "Last year": 365}


class anaScreen(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color=baseColor)

        self.db = AnalysisDb()
        self.report = None
        self.rulesText = ""
        self.resultQueue = queue.Queue()
        self.pollJob = None
        self.busy = False
        self.aiText = ""

        # ============= the parent frame configure ==========
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=0)
        self.rowconfigure(1, weight=0)
        self.rowconfigure(2, weight=1)

        # ====== header =========
        self.header = ctk.CTkFrame(self, fg_color="transparent")
        self.header.grid(row=0, column=0, columnspan=2, padx=15, pady=(15, 5), sticky="ew")
        self.header.columnconfigure(0, weight=1)

        self.title = ctk.CTkLabel(self.header, text="Stock analysis", text_color=accentColor,
                                  font=("Impact", 28, "bold"))
        self.title.grid(row=0, column=0, sticky="w")
        self.subtitle = ctk.CTkLabel(self.header, text="Calculated findings and AI insights on stock and movements",
                                     text_color=("gray40", "gray60"), font=("Segoe UI", 13))
        self.subtitle.grid(row=1, column=0, sticky="w")

        # ====== controls =========
        self.controls = ctk.CTkFrame(self, fg_color=cardColor, corner_radius=15)
        self.controls.grid(row=1, column=0, columnspan=2, padx=10, pady=5, sticky="ew")
        self.controls.columnconfigure(4, weight=1)

        self.periodCombo = ctk.CTkComboBox(self.controls, values=list(PERIODS.keys()),
                                           state="readonly", width=150, height=34, border_width=2)
        self.periodCombo.set("Last 30 days")
        self.periodCombo.grid(row=0, column=0, padx=(15, 8), pady=12)

        self.languageCombo = ctk.CTkComboBox(self.controls, values=list(LANGUAGES.keys()),
                                             state="readonly", width=130, height=34, border_width=2)
        self.languageCombo.set("Français")
        self.languageCombo.grid(row=0, column=1, padx=(0, 8), pady=12)

        self.analyzeBtn = ctk.CTkButton(self.controls, text="Analyze", width=110, height=34,
                                        font=ctk.CTkFont("monospace", 14, "bold"),
                                        command=self.runRules)
        self.analyzeBtn.grid(row=0, column=2, padx=(0, 8), pady=12)

        self.aiBtn = ctk.CTkButton(self.controls, text="Ask AI", width=110, height=34,
                                   fg_color="transparent", border_width=2, border_color=accentColor,
                                   hover_color=hoverColor, text_color=("gray10", "gray90"),
                                   font=ctk.CTkFont("monospace", 14, "bold"), command=self.askAi)
        self.aiBtn.grid(row=0, column=3, padx=(0, 8), pady=12)

        self.statusLabel = ctk.CTkLabel(self.controls, text="", font=("Segoe UI", 12), anchor="w")
        self.statusLabel.grid(row=0, column=4, padx=(8, 15), pady=12, sticky="ew")

        ctk.CTkButton(self.controls, text="Export TXT", width=100, height=34,
                      command=self.exportReport).grid(row=0, column=5, padx=(0, 15), pady=12)

        # ====== left card: calculated findings =========
        self.rulesCard = ctk.CTkFrame(self, fg_color=cardColor, corner_radius=15)
        self.rulesCard.grid(row=2, column=0, padx=(10, 5), pady=(5, 10), sticky="nsew")
        self.rulesCard.columnconfigure(0, weight=1)
        self.rulesCard.rowconfigure(1, weight=1)
        ctk.CTkLabel(self.rulesCard, text="Calculated findings",
                     font=("Segoe UI", 16, "bold")).grid(row=0, column=0, padx=15, pady=(15, 8), sticky="w")
        self.leftBox = ctk.CTkTextbox(self.rulesCard, wrap="word", font=("Segoe UI", 13))
        self.leftBox.grid(row=1, column=0, padx=15, pady=(0, 15), sticky="nsew")

        # ====== right card: AI analysis =========
        self.aiCard = ctk.CTkFrame(self, fg_color=cardColor, corner_radius=15)
        self.aiCard.grid(row=2, column=1, padx=(5, 10), pady=(5, 10), sticky="nsew")
        self.aiCard.columnconfigure(0, weight=1)
        self.aiCard.rowconfigure(1, weight=1)
        ctk.CTkLabel(self.aiCard, text="AI analysis",
                     font=("Segoe UI", 16, "bold")).grid(row=0, column=0, padx=15, pady=(15, 8), sticky="w")
        self.rightBox = ctk.CTkTextbox(self.aiCard, wrap="word", font=("Segoe UI", 13))
        self.rightBox.grid(row=1, column=0, padx=15, pady=(0, 15), sticky="nsew")

        self.setText(self.rightBox, "Press 'Ask AI' to get an analysis written by the AI.")
        self.runRules()

    # ============ helpers ============
    # Read-only textbox: unlock, write, then lock
    def setText(self, box, text):
        box.configure(state="normal")
        box.delete("1.0", "end")
        box.insert("1.0", text)
        box.configure(state="disabled")

    def setStatus(self, text, ok=True):
        self.statusLabel.configure(text=text, text_color="green" if ok else "#e74c3c")

    # ============ A3: Calculated findings ============
    def runRules(self):
        self.aiText = ""
        days = PERIODS[self.periodCombo.get()]
        self.report = self.db.getReport(days)
        sections = buildInsights(self.report)
        self.rulesText = insightsToText(self.report, sections)
        self.setText(self.leftBox, self.rulesText)

        if self.report["products"]:
            self.setStatus("Findings updated.")
        else:
            self.setStatus("No products found in the database.", ok=False)

    # ============ A4 + A5: AI ============
    def askAi(self):
        if self.busy:
            return
        self.runRules()                              # Make sure findings are up to date
        if not self.report["products"]:
            return

        prompt = buildPrompt(self.report, self.rulesText, LANGUAGES[self.languageCombo.get()])

        self.busy = True
        self.aiBtn.configure(state="disabled")
        self.setText(self.rightBox, "Asking the AI... it may try several providers and take up to a minute.")
        self.setStatus("Asking the AI...")

        threading.Thread(target=self.worker, args=(prompt,), daemon=True).start()
        self.pollJob = self.after(200, self.pollResult)

    # Runs in a thread: calls AI and puts the result in the queue (no UI changes here)
    def worker(self, prompt):
        self.resultQueue.put(askAI(prompt))

    # Runs on the main thread: checks every 200ms if the result is ready
    def pollResult(self):
        try:
            ok, text = self.resultQueue.get_nowait()
        except queue.Empty:
            self.pollJob = self.after(200, self.pollResult)
            return

        self.pollJob = None
        self.busy = False
        self.aiBtn.configure(state="normal")

        if ok:
            self.setText(self.rightBox, text)
            self.aiText = text
            self.setStatus("AI analysis ready. Always double-check it against the calculated findings.")
        else:
            self.setText(self.rightBox, text)            
            self.setStatus("AI unavailable. The calculated findings on the left are still valid.", ok=False)

    def destroy(self):
        # Cancel the timer so switching screens does not cause an error
        if self.pollJob:
            self.after_cancel(self.pollJob)
        super().destroy()
    
    def exportReport(self):
        sections = [("CALCULATED FINDINGS", self.rulesText)]
        if self.aiText:                                # the export works even without AI
            sections.append(("AI ANALYSIS", self.aiText))
        exportTxt("stock_analysis", sections)