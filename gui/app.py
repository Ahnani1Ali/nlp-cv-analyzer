"""
Interface graphique Tkinter — CV Screener Dashboard.
Thème sombre moderne avec classement des candidats,
visualisation des scores, et détails interactifs.
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import threading
import sys
import os
import math

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import (APP_TITLE, WINDOW_SIZE, COLORS, WEIGHTS)


class CVScreenerApp:
    """Application principale Tkinter."""

    def __init__(self, db_manager, scorer=None):
        self.db = db_manager
        self.scorer = scorer
        self.selected_job_id = None
        self.results_cache = []

        # ── Fenêtre principale ──
        self.root = tk.Tk()
        self.root.title(APP_TITLE)
        self.root.geometry(WINDOW_SIZE)
        self.root.configure(bg=COLORS["bg_dark"])
        self.root.minsize(1200, 700)

        # ── Style ttk ──
        self._configure_styles()

        # ── Layout principal ──
        self._build_layout()

        # ── Charger les données ──
        self._refresh_job_list()
        self._refresh_stats()

    def run(self):
        self.root.mainloop()

    # ═══════════════════════════════════════════════════════════
    #  STYLES
    # ═══════════════════════════════════════════════════════════
    def _configure_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        # Background général
        style.configure(".", background=COLORS["bg_dark"],
                        foreground=COLORS["text"], font=("Segoe UI", 10))

        # Frames
        style.configure("Dark.TFrame", background=COLORS["bg_dark"])
        style.configure("Card.TFrame", background=COLORS["bg_card"])
        style.configure("Sidebar.TFrame", background=COLORS["bg_sidebar"])

        # Labels
        style.configure("Title.TLabel", background=COLORS["bg_dark"],
                        foreground=COLORS["white"], font=("Segoe UI", 22, "bold"))
        style.configure("Subtitle.TLabel", background=COLORS["bg_dark"],
                        foreground=COLORS["text_muted"], font=("Segoe UI", 11))
        style.configure("Card.TLabel", background=COLORS["bg_card"],
                        foreground=COLORS["text"], font=("Segoe UI", 10))
        style.configure("CardTitle.TLabel", background=COLORS["bg_card"],
                        foreground=COLORS["white"], font=("Segoe UI", 13, "bold"))
        style.configure("Stat.TLabel", background=COLORS["bg_card"],
                        foreground=COLORS["accent_light"], font=("Segoe UI", 28, "bold"))
        style.configure("StatLabel.TLabel", background=COLORS["bg_card"],
                        foreground=COLORS["text_muted"], font=("Segoe UI", 9))
        style.configure("Sidebar.TLabel", background=COLORS["bg_sidebar"],
                        foreground=COLORS["text"], font=("Segoe UI", 10))
        style.configure("SideTitle.TLabel", background=COLORS["bg_sidebar"],
                        foreground=COLORS["white"], font=("Segoe UI", 12, "bold"))
        style.configure("Score.TLabel", background=COLORS["bg_card"],
                        foreground=COLORS["success"], font=("Segoe UI", 16, "bold"))
        style.configure("Rank.TLabel", background=COLORS["accent"],
                        foreground=COLORS["white"], font=("Segoe UI", 11, "bold"))

        # Buttons
        style.configure("Accent.TButton", background=COLORS["accent"],
                        foreground=COLORS["white"], font=("Segoe UI", 10, "bold"),
                        padding=(16, 8))
        style.map("Accent.TButton",
                  background=[("active", COLORS["accent_light"])],
                  foreground=[("active", COLORS["white"])])

        style.configure("Danger.TButton", background=COLORS["danger"],
                        foreground=COLORS["white"], font=("Segoe UI", 9),
                        padding=(10, 5))

        style.configure("Secondary.TButton", background=COLORS["border"],
                        foreground=COLORS["text"], font=("Segoe UI", 9),
                        padding=(12, 6))

        # Combobox
        style.configure("Dark.TCombobox", fieldbackground=COLORS["bg_card"],
                        background=COLORS["bg_card"], foreground=COLORS["text"],
                        selectbackground=COLORS["accent"])

        # Progressbar
        style.configure("Accent.Horizontal.TProgressbar",
                        background=COLORS["accent"],
                        troughcolor=COLORS["bg_dark"])

        # Treeview
        style.configure("Dark.Treeview",
                        background=COLORS["bg_card"],
                        foreground=COLORS["text"],
                        fieldbackground=COLORS["bg_card"],
                        rowheight=48,
                        font=("Segoe UI", 10))
        style.configure("Dark.Treeview.Heading",
                        background=COLORS["bg_sidebar"],
                        foreground=COLORS["text_muted"],
                        font=("Segoe UI", 9, "bold"))
        style.map("Dark.Treeview",
                  background=[("selected", COLORS["accent"])],
                  foreground=[("selected", COLORS["white"])])

    # ═══════════════════════════════════════════════════════════
    #  LAYOUT PRINCIPAL
    # ═══════════════════════════════════════════════════════════
    def _build_layout(self):
        # Container principal
        main = ttk.Frame(self.root, style="Dark.TFrame")
        main.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        # ── Header ──
        self._build_header(main)

        # ── Content area ──
        content = ttk.Frame(main, style="Dark.TFrame")
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))

        # ── Sidebar gauche (sélection offre + stats) ──
        sidebar = ttk.Frame(content, style="Sidebar.TFrame", width=320)
        sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))
        sidebar.pack_propagate(False)
        self._build_sidebar(sidebar)

        # ── Zone centrale (tableau + détails) ──
        center = ttk.Frame(content, style="Dark.TFrame")
        center.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self._build_center(center)

    def _build_header(self, parent):
        header = ttk.Frame(parent, style="Dark.TFrame")
        header.pack(fill=tk.X, padx=20, pady=(18, 10))

        # Titre
        title_frame = ttk.Frame(header, style="Dark.TFrame")
        title_frame.pack(side=tk.LEFT)

        ttk.Label(title_frame, text="⬡  CV Screener",
                  style="Title.TLabel").pack(side=tk.LEFT)
        ttk.Label(title_frame, text="   Multilingual AI-Powered Screening",
                  style="Subtitle.TLabel").pack(side=tk.LEFT, padx=(10, 0), pady=(6, 0))

        # Boutons header
        btn_frame = ttk.Frame(header, style="Dark.TFrame")
        btn_frame.pack(side=tk.RIGHT)

        ttk.Button(btn_frame, text="⟳ Rafraîchir", style="Secondary.TButton",
                   command=self._refresh_all).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="▶ Lancer le Screening", style="Accent.TButton",
                   command=self._run_screening).pack(side=tk.LEFT, padx=5)

        # Séparateur
        sep = tk.Frame(parent, bg=COLORS["border"], height=1)
        sep.pack(fill=tk.X, padx=20)

    # ═══════════════════════════════════════════════════════════
    #  SIDEBAR
    # ═══════════════════════════════════════════════════════════
    def _build_sidebar(self, parent):
        pad = {"padx": 15, "pady": 5}

        # ── Sélection offre ──
        ttk.Label(parent, text="OFFRE D'EMPLOI", style="SideTitle.TLabel"
                  ).pack(**pad, anchor=tk.W, pady=(15, 5))

        self.job_combo = ttk.Combobox(parent, state="readonly", width=35,
                                       style="Dark.TCombobox")
        self.job_combo.pack(**pad, fill=tk.X)
        self.job_combo.bind("<<ComboboxSelected>>", self._on_job_selected)

        # Description offre
        self.job_desc_text = tk.Text(parent, height=8, wrap=tk.WORD,
                                      bg=COLORS["bg_card"], fg=COLORS["text"],
                                      font=("Segoe UI", 9), relief=tk.FLAT,
                                      padx=10, pady=8, insertbackground=COLORS["text"])
        self.job_desc_text.pack(**pad, fill=tk.X, pady=(5, 10))
        self.job_desc_text.config(state=tk.DISABLED)

        # Séparateur
        tk.Frame(parent, bg=COLORS["border"], height=1).pack(fill=tk.X, padx=15, pady=5)

        # ── Stats Cards ──
        ttk.Label(parent, text="STATISTIQUES", style="SideTitle.TLabel"
                  ).pack(**pad, anchor=tk.W, pady=(10, 5))

        stats_grid = ttk.Frame(parent, style="Sidebar.TFrame")
        stats_grid.pack(**pad, fill=tk.X)

        self.stat_labels = {}
        stat_items = [
            ("total_candidates", "Candidats", "0"),
            ("avg_score", "Score Moyen", "—"),
            ("top_score", "Meilleur Score", "—"),
            ("high_match", "Profils Forts", "0"),
        ]
        for i, (key, label, default) in enumerate(stat_items):
            row, col = divmod(i, 2)
            card = ttk.Frame(stats_grid, style="Card.TFrame")
            card.grid(row=row, column=col, padx=4, pady=4, sticky="nsew")
            stats_grid.columnconfigure(col, weight=1)

            val_lbl = ttk.Label(card, text=default, style="Stat.TLabel")
            val_lbl.pack(padx=10, pady=(10, 0))
            ttk.Label(card, text=label, style="StatLabel.TLabel"
                      ).pack(padx=10, pady=(0, 8))
            self.stat_labels[key] = val_lbl

        # Séparateur
        tk.Frame(parent, bg=COLORS["border"], height=1).pack(fill=tk.X, padx=15, pady=10)

        # ── Distribution des scores ──
        ttk.Label(parent, text="DISTRIBUTION", style="SideTitle.TLabel"
                  ).pack(**pad, anchor=tk.W, pady=(5, 5))

        self.dist_canvas = tk.Canvas(parent, height=120, bg=COLORS["bg_sidebar"],
                                      highlightthickness=0)
        self.dist_canvas.pack(**pad, fill=tk.X)

        # ── Pondérations ──
        tk.Frame(parent, bg=COLORS["border"], height=1).pack(fill=tk.X, padx=15, pady=10)
        ttk.Label(parent, text="PONDÉRATIONS", style="SideTitle.TLabel"
                  ).pack(**pad, anchor=tk.W, pady=(5, 5))

        weights_frame = ttk.Frame(parent, style="Sidebar.TFrame")
        weights_frame.pack(**pad, fill=tk.X)

        weight_names = {
            "semantic_similarity": "Sémantique BERT",
            "skill_match": "Compétences",
            "experience_score": "Expérience",
            "education_score": "Formation",
        }
        for key, name in weight_names.items():
            wf = ttk.Frame(weights_frame, style="Sidebar.TFrame")
            wf.pack(fill=tk.X, pady=2)
            ttk.Label(wf, text=name, style="Sidebar.TLabel", width=16
                      ).pack(side=tk.LEFT)
            pct = int(WEIGHTS[key] * 100)
            bar_frame = tk.Frame(wf, bg=COLORS["bg_dark"], height=8)
            bar_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
            bar = tk.Frame(bar_frame, bg=COLORS["accent"], height=8,
                           width=max(2, int(pct * 1.5)))
            bar.place(x=0, y=0, height=8)
            ttk.Label(wf, text=f"{pct}%", style="Sidebar.TLabel", width=5
                      ).pack(side=tk.RIGHT)

    # ═══════════════════════════════════════════════════════════
    #  ZONE CENTRALE
    # ═══════════════════════════════════════════════════════════
    def _build_center(self, parent):
        # ── Barre de recherche ──
        search_frame = ttk.Frame(parent, style="Dark.TFrame")
        search_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(search_frame, text="CLASSEMENT DES CANDIDATS",
                  style="Title.TLabel",
                  font=("Segoe UI", 14, "bold")).pack(side=tk.LEFT)

        self.search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=self.search_var,
                                bg=COLORS["bg_card"], fg=COLORS["text"],
                                font=("Segoe UI", 10), insertbackground=COLORS["text"],
                                relief=tk.FLAT, width=25)
        search_entry.insert(0, "🔍  Rechercher un candidat...")
        search_entry.bind("<FocusIn>", lambda e: search_entry.delete(0, tk.END)
                          if search_entry.get().startswith("🔍") else None)
        search_entry.pack(side=tk.RIGHT, ipady=6, padx=5)
        self.search_var.trace_add("write", self._filter_results)

        # Export button
        ttk.Button(search_frame, text="📊 Exporter", style="Secondary.TButton",
                   command=self._export_results).pack(side=tk.RIGHT, padx=5)

        # ── Tableau principal ──
        tree_frame = ttk.Frame(parent, style="Dark.TFrame")
        tree_frame.pack(fill=tk.BOTH, expand=True)

        columns = ("rank", "name", "lang", "total", "semantic",
                   "skills", "experience", "education", "matched")
        self.tree = ttk.Treeview(tree_frame, columns=columns,
                                  show="headings", style="Dark.Treeview",
                                  selectmode="browse")

        # Définir colonnes
        col_defs = [
            ("rank",       "#",             50,  tk.CENTER),
            ("name",       "Candidat",      180, tk.W),
            ("lang",       "Langue",        65,  tk.CENTER),
            ("total",      "Score Total",   100, tk.CENTER),
            ("semantic",   "Sémantique",    90,  tk.CENTER),
            ("skills",     "Compétences",   90,  tk.CENTER),
            ("experience", "Expérience",    85,  tk.CENTER),
            ("education",  "Formation",     80,  tk.CENTER),
            ("matched",    "Skills Match",  200, tk.W),
        ]
        for col_id, heading, width, anchor in col_defs:
            self.tree.heading(col_id, text=heading,
                              command=lambda c=col_id: self._sort_column(c))
            self.tree.column(col_id, width=width, anchor=anchor, minwidth=50)

        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL,
                                   command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Bind selection
        self.tree.bind("<<TreeviewSelect>>", self._on_candidate_selected)

        # ── Panneau détails candidat ──
        self._build_detail_panel(parent)

        # ── Progressbar ──
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            parent, variable=self.progress_var,
            style="Accent.Horizontal.TProgressbar",
            maximum=100
        )
        self.progress_label = ttk.Label(parent, text="", style="Subtitle.TLabel")

    def _build_detail_panel(self, parent):
        """Panneau de détails d'un candidat sélectionné."""
        self.detail_frame = ttk.Frame(parent, style="Card.TFrame")
        self.detail_frame.pack(fill=tk.X, pady=(10, 0), ipady=5)

        # Header du panneau
        header = ttk.Frame(self.detail_frame, style="Card.TFrame")
        header.pack(fill=tk.X, padx=15, pady=(10, 5))

        self.detail_name = ttk.Label(header, text="Sélectionnez un candidat",
                                      style="CardTitle.TLabel")
        self.detail_name.pack(side=tk.LEFT)

        self.detail_score = ttk.Label(header, text="", style="Score.TLabel")
        self.detail_score.pack(side=tk.RIGHT)

        # Corps du détail
        body = ttk.Frame(self.detail_frame, style="Card.TFrame")
        body.pack(fill=tk.X, padx=15, pady=(0, 10))

        # Score bars
        self.detail_bars_frame = ttk.Frame(body, style="Card.TFrame")
        self.detail_bars_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Info panel
        self.detail_info_frame = ttk.Frame(body, style="Card.TFrame")
        self.detail_info_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(15, 0))

        self.detail_info_text = tk.Text(self.detail_info_frame, height=5, width=45,
                                         wrap=tk.WORD, bg=COLORS["bg_card"],
                                         fg=COLORS["text"], font=("Segoe UI", 9),
                                         relief=tk.FLAT, padx=5, pady=5)
        self.detail_info_text.pack(fill=tk.BOTH, expand=True)
        self.detail_info_text.config(state=tk.DISABLED)

    # ═══════════════════════════════════════════════════════════
    #  VISUALISATIONS
    # ═══════════════════════════════════════════════════════════
    def _draw_score_bars(self, scores: dict):
        """Dessine les barres de score dans le panneau détails."""
        for widget in self.detail_bars_frame.winfo_children():
            widget.destroy()

        bars_data = [
            ("Sémantique BERT",  scores.get("semantic_score", 0)),
            ("Compétences",      scores.get("skill_match_score", 0)),
            ("Expérience",       scores.get("experience_score", 0)),
            ("Formation",        scores.get("education_score", 0)),
        ]

        for label_text, value in bars_data:
            row = ttk.Frame(self.detail_bars_frame, style="Card.TFrame")
            row.pack(fill=tk.X, pady=3)

            ttk.Label(row, text=label_text, style="Card.TLabel",
                      width=18).pack(side=tk.LEFT)

            # Barre de progression custom
            bar_bg = tk.Frame(row, bg=COLORS["bg_dark"], height=14)
            bar_bg.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 10))
            bar_bg.update_idletasks()

            width = max(2, int(value * 200))
            color = (COLORS["score_high"] if value >= 0.7
                     else COLORS["score_mid"] if value >= 0.4
                     else COLORS["score_low"])
            bar = tk.Frame(bar_bg, bg=color, height=14, width=width)
            bar.place(x=0, y=0, height=14)

            ttk.Label(row, text=f"{value:.0%}", style="Card.TLabel",
                      width=6).pack(side=tk.RIGHT)

    def _draw_distribution(self, dist: dict):
        """Dessine le graphique de distribution des scores."""
        c = self.dist_canvas
        c.delete("all")
        w = c.winfo_width() or 260
        h = c.winfo_height() or 120

        if not dist or dist.get("total", 0) == 0:
            c.create_text(w // 2, h // 2, text="Aucune donnée",
                          fill=COLORS["text_muted"], font=("Segoe UI", 10))
            return

        total = max(dist.get("total", 1), 1)
        categories = [
            ("Fort\n≥70%",   dist.get("high", 0), COLORS["score_high"]),
            ("Moyen\n40-70%", dist.get("mid", 0),  COLORS["score_mid"]),
            ("Faible\n<40%",  dist.get("low", 0),  COLORS["score_low"]),
        ]

        bar_width = (w - 60) // 3
        max_count = max(cat[1] for cat in categories) or 1
        x_start = 30

        for i, (label, count, color) in enumerate(categories):
            x = x_start + i * (bar_width + 10)
            bar_h = max(4, int((count / max_count) * (h - 45)))
            y_top = h - 25 - bar_h

            # Barre
            c.create_rectangle(x, y_top, x + bar_width, h - 25,
                               fill=color, outline="", width=0)
            # Valeur
            c.create_text(x + bar_width // 2, y_top - 8, text=str(count),
                          fill=color, font=("Segoe UI", 10, "bold"))
            # Label
            c.create_text(x + bar_width // 2, h - 10, text=label,
                          fill=COLORS["text_muted"], font=("Segoe UI", 7))

    # ═══════════════════════════════════════════════════════════
    #  LOGIQUE MÉTIER
    # ═══════════════════════════════════════════════════════════
    def _refresh_job_list(self):
        jobs = self.db.get_all_job_offers()
        self.jobs_data = {j["id"]: j for j in jobs}
        display = [f"[{j['id']}] {j['title']}" for j in jobs]
        self.job_combo["values"] = display
        if display:
            self.job_combo.current(0)
            self._on_job_selected(None)

    def _on_job_selected(self, event):
        sel = self.job_combo.get()
        if not sel:
            return
        try:
            job_id = int(sel.split("]")[0].replace("[", ""))
        except (ValueError, IndexError):
            return

        self.selected_job_id = job_id
        job = self.jobs_data.get(job_id, {})

        # Afficher la description
        self.job_desc_text.config(state=tk.NORMAL)
        self.job_desc_text.delete("1.0", tk.END)

        skills_str = ", ".join(job.get("required_skills", []))
        desc = (
            f"{job.get('description', '')}\n\n"
            f"📋 Compétences : {skills_str}\n"
            f"📅 Expérience min : {job.get('min_experience', 0)} ans\n"
            f"🎓 Formation min : {job.get('min_education', '—')}"
        )
        self.job_desc_text.insert("1.0", desc)
        self.job_desc_text.config(state=tk.DISABLED)

        # Charger les résultats
        self._load_results(job_id)

    def _load_results(self, job_id: int):
        """Charge les résultats de screening depuis la BDD."""
        results = self.db.get_ranked_results(job_id)
        self.results_cache = results
        self._populate_tree(results)
        self._refresh_stats(job_id)

    def _populate_tree(self, results: list):
        """Remplit le tableau avec les résultats."""
        self.tree.delete(*self.tree.get_children())

        for i, r in enumerate(results):
            rank = r.get("rank", i + 1)
            name = r.get("name", "?")
            lang = r.get("detected_lang", "?").upper()
            total = r.get("total_score", 0)
            semantic = r.get("semantic_score", 0)
            skill = r.get("skill_match_score", 0)
            exp = r.get("experience_score", 0)
            edu = r.get("education_score", 0)

            details = r.get("details", {})
            if isinstance(details, str):
                try:
                    details = json.loads(details)
                except:
                    details = {}
            matched = ", ".join(details.get("matched_skills", [])[:5])
            if len(details.get("matched_skills", [])) > 5:
                matched += "..."

            # Tags selon le score
            tag = "high" if total >= 0.7 else "mid" if total >= 0.4 else "low"

            self.tree.insert("", tk.END, values=(
                f"#{rank}",
                name,
                lang,
                f"{total:.0%}",
                f"{semantic:.0%}",
                f"{skill:.0%}",
                f"{exp:.0%}",
                f"{edu:.0%}",
                matched,
            ), tags=(tag,))

        # Couleurs des tags
        self.tree.tag_configure("high", foreground=COLORS["score_high"])
        self.tree.tag_configure("mid", foreground=COLORS["score_mid"])
        self.tree.tag_configure("low", foreground=COLORS["score_low"])

    def _on_candidate_selected(self, event):
        """Affiche les détails d'un candidat sélectionné."""
        sel = self.tree.selection()
        if not sel:
            return

        item = self.tree.item(sel[0])
        values = item["values"]
        rank_idx = int(str(values[0]).replace("#", "")) - 1

        if rank_idx < 0 or rank_idx >= len(self.results_cache):
            return

        r = self.results_cache[rank_idx]
        details = r.get("details", {})
        if isinstance(details, str):
            try:
                details = json.loads(details)
            except:
                details = {}

        # Mettre à jour le panneau
        self.detail_name.config(text=f"#{r.get('rank', '?')}  {r.get('name', '?')}")

        total = r.get("total_score", 0)
        color = (COLORS["score_high"] if total >= 0.7
                 else COLORS["score_mid"] if total >= 0.4
                 else COLORS["score_low"])
        self.detail_score.config(text=f"{total:.1%}", foreground=color)

        # Barres de score
        self._draw_score_bars(r)

        # Infos détaillées
        matched = details.get("matched_skills", [])
        missing = details.get("missing_skills", [])
        cv_skills = details.get("cv_skills", [])
        cv_exp = details.get("cv_experience", 0)
        cv_edu = details.get("cv_education", "—")

        info = (
            f"📧 {r.get('email', '—')}\n"
            f"🌐 Langue détectée : {r.get('detected_lang', '?').upper()}\n"
            f"📅 Expérience : {cv_exp} ans\n"
            f"🎓 Formation : {cv_edu}\n\n"
            f"✅ Compétences matchées ({len(matched)}) :\n   {', '.join(matched) or '—'}\n\n"
            f"❌ Compétences manquantes ({len(missing)}) :\n   {', '.join(missing) or '—'}\n\n"
            f"🔧 Toutes compétences ({len(cv_skills)}) :\n   {', '.join(cv_skills[:15])}"
        )
        if len(cv_skills) > 15:
            info += "..."

        self.detail_info_text.config(state=tk.NORMAL)
        self.detail_info_text.delete("1.0", tk.END)
        self.detail_info_text.insert("1.0", info)
        self.detail_info_text.config(state=tk.DISABLED)

    def _refresh_stats(self, job_id: int = None):
        """Met à jour les statistiques."""
        total = self.db.candidate_count()
        self.stat_labels["total_candidates"].config(text=str(total))

        if job_id:
            dist = self.db.get_score_distribution(job_id)
            avg = dist.get("avg_score", 0) or 0
            top = dist.get("max_score", 0) or 0
            high = dist.get("high", 0) or 0

            self.stat_labels["avg_score"].config(text=f"{avg:.0%}")
            self.stat_labels["top_score"].config(text=f"{top:.0%}")
            self.stat_labels["high_match"].config(text=str(high))

            self._draw_distribution(dist)
        else:
            self.dist_canvas.delete("all")

    def _refresh_all(self):
        self._refresh_job_list()

    def _filter_results(self, *args):
        """Filtre le tableau selon la recherche."""
        query = self.search_var.get().lower().strip()
        if not query or query.startswith("🔍"):
            self._populate_tree(self.results_cache)
            return

        filtered = [r for r in self.results_cache
                    if query in r.get("name", "").lower()]
        self._populate_tree(filtered)

    def _sort_column(self, col):
        """Tri par colonne."""
        key_map = {
            "rank": "rank", "name": "name", "total": "total_score",
            "semantic": "semantic_score", "skills": "skill_match_score",
            "experience": "experience_score", "education": "education_score",
        }
        sort_key = key_map.get(col)
        if not sort_key:
            return

        reverse = True if sort_key != "name" else False
        self.results_cache.sort(key=lambda x: x.get(sort_key, 0), reverse=reverse)
        self._populate_tree(self.results_cache)

    # ═══════════════════════════════════════════════════════════
    #  SCREENING
    # ═══════════════════════════════════════════════════════════
    def _run_screening(self):
        """Lance le screening dans un thread séparé."""
        if not self.selected_job_id:
            messagebox.showwarning("Attention", "Veuillez sélectionner une offre d'emploi.")
            return

        if not self.scorer:
            messagebox.showerror("Erreur",
                                 "Le scorer n'est pas initialisé.\n"
                                 "Vérifiez que sentence-transformers est installé.")
            return

        # Afficher la progress bar
        self.progress_bar.pack(fill=tk.X, pady=(5, 0))
        self.progress_label.pack(anchor=tk.W)
        self.progress_var.set(0)

        thread = threading.Thread(target=self._screening_worker, daemon=True)
        thread.start()

    def _screening_worker(self):
        """Worker thread pour le screening."""
        try:
            job = self.db.get_job_offer(self.selected_job_id)
            if not job:
                return

            candidates = self.db.get_all_candidates()
            total = len(candidates)

            if total == 0:
                self.root.after(0, lambda: messagebox.showinfo(
                    "Info", "Aucun candidat en base. Lancez d'abord le chargement des données."))
                return

            self.root.after(0, lambda: self.progress_label.config(
                text=f"Screening de {total} candidats..."))

            def progress_cb(current, tot):
                pct = (current / tot) * 100
                self.root.after(0, lambda p=pct, c=current, t=tot: [
                    self.progress_var.set(p),
                    self.progress_label.config(text=f"Candidat {c}/{t} — {p:.0f}%")
                ])

            results = self.scorer.batch_score(
                candidates=candidates,
                job_description=job["description"],
                required_skills=job.get("required_skills", []),
                min_experience=job.get("min_experience", 0),
                min_education=job.get("min_education", ""),
                progress_callback=progress_cb,
            )

            # Sauvegarder les résultats
            for r in results:
                self.db.upsert_screening_result(
                    candidate_id=r["candidate_id"],
                    job_offer_id=self.selected_job_id,
                    semantic_score=r["semantic_score"],
                    skill_match_score=r["skill_match_score"],
                    experience_score=r["experience_score"],
                    education_score=r["education_score"],
                    total_score=r["total_score"],
                    details=r.get("details", {}),
                )
            self.db.update_ranks(self.selected_job_id)

            # Rafraîchir l'UI
            self.root.after(0, lambda: [
                self._load_results(self.selected_job_id),
                self.progress_label.config(text=f"✅ Screening terminé — {total} candidats évalués"),
            ])

        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror(
                "Erreur", f"Erreur lors du screening :\n{e}"))
        finally:
            self.root.after(2000, lambda: [
                self.progress_bar.pack_forget(),
                self.progress_label.pack_forget(),
            ])

    # ═══════════════════════════════════════════════════════════
    #  EXPORT
    # ═══════════════════════════════════════════════════════════
    def _export_results(self):
        """Exporte les résultats en CSV."""
        if not self.results_cache:
            messagebox.showinfo("Info", "Aucun résultat à exporter.")
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv"), ("JSON", "*.json")],
            title="Exporter les résultats"
        )
        if not filepath:
            return

        try:
            if filepath.endswith(".json"):
                with open(filepath, "w", encoding="utf-8") as f:
                    json.dump(self.results_cache, f, indent=2, ensure_ascii=False)
            else:
                import csv
                with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
                    writer = csv.writer(f, delimiter=";")
                    writer.writerow(["Rang", "Nom", "Langue", "Score Total",
                                     "Sémantique", "Compétences", "Expérience",
                                     "Formation", "Email"])
                    for r in self.results_cache:
                        writer.writerow([
                            r.get("rank", ""),
                            r.get("name", ""),
                            r.get("detected_lang", ""),
                            f"{r.get('total_score', 0):.2%}",
                            f"{r.get('semantic_score', 0):.2%}",
                            f"{r.get('skill_match_score', 0):.2%}",
                            f"{r.get('experience_score', 0):.2%}",
                            f"{r.get('education_score', 0):.2%}",
                            r.get("email", ""),
                        ])

            messagebox.showinfo("Export", f"Résultats exportés :\n{filepath}")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur d'export :\n{e}")
