import customtkinter as ctk
import random
from tkinter import messagebox
import sys

# --- LOCAL AUTH CONFIGURATION ---
VALID_KEYS = [
    "SWANIC-LT-7K2X-9P4Q",
    "SWANIC-LT-1M5V-3Z8R",
    "SWANIC-LT-6G9N-2B1Y",
    "SWANIC-LT-4D0S-8W6K"
]
# --------------------------------

class SiegeDraftApp(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.title("Swanic, SiegeCircuit Tournaments Draft Maker")
        self.geometry("700x850")
        self.attributes("-topmost", True)
        
        # Ensure the whole app closes when this window is closed
        self.protocol("WM_DELETE_WINDOW", lambda: sys.exit())
        
        ctk.set_appearance_mode("dark")
        
        # Main Container
        self.main_frame = ctk.CTkFrame(self, fg_color="#121212", corner_radius=15)
        self.main_frame.pack(padx=20, pady=20, fill="both", expand=True)

        # Header
        self.header_label = ctk.CTkLabel(
            self.main_frame, 
            text="SIEGECIRCUIT TOURNAMENTS", 
            font=ctk.CTkFont(family="Bahnschrift", size=28, weight="bold"),
            text_color="#f6c400"
        )
        self.header_label.pack(pady=(25, 0))

        self.subheader_label = ctk.CTkLabel(
            self.main_frame, 
            text="DRAFT MAKER", 
            font=ctk.CTkFont(family="Bahnschrift", size=22, weight="bold"),
            text_color="#ffffff"
        )
        self.subheader_label.pack(pady=(0, 20))

        # Divider
        self.divider = ctk.CTkFrame(self.main_frame, height=2, fg_color="#00509d")
        self.divider.pack(fill="x", padx=40, pady=10)

        # Player Input Section
        self.input_label = ctk.CTkLabel(
            self.main_frame, 
            text="INPUT PLAYER ROSTER", 
            font=ctk.CTkFont(family="Bahnschrift", size=14, weight="bold"),
            text_color="#f6c400"
        )
        self.input_label.pack(anchor="w", padx=45, pady=(15, 5))

        self.player_input = ctk.CTkTextbox(
            self.main_frame, 
            width=550, 
            height=180, 
            fg_color="#181818",
            border_color="#333333",
            border_width=1,
            font=ctk.CTkFont(family="Consolas", size=14)
        )
        self.player_input.pack(padx=40, pady=(0, 20))

        # Settings Section
        self.settings_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.settings_frame.pack(padx=40, fill="x", pady=10)

        self.team_count_label = ctk.CTkLabel(
            self.settings_frame, 
            text="TEAMS TO GENERATE:", 
            font=ctk.CTkFont(family="Bahnschrift", size=14),
            text_color="#ffffff"
        )
        self.team_count_label.pack(side="left", padx=(5, 10))

        self.team_count = ctk.CTkComboBox(
            self.settings_frame, 
            values=["2", "3", "4", "5", "6", "8", "10"], 
            width=100,
            fg_color="#1e1e1e",
            button_color="#00509d",
            border_color="#00509d",
            font=ctk.CTkFont(family="Bahnschrift", size=14)
        )
        self.team_count.set("2")
        self.team_count.pack(side="left")

        # Action Button
        self.randomize_btn = ctk.CTkButton(
            self.main_frame, 
            text="[ EXECUTE DRAFT ]", 
            command=self.generate_draft,
            fg_color="#f6c400",
            hover_color="#e5b800",
            text_color="#000000",
            font=ctk.CTkFont(family="Bahnschrift", size=18, weight="bold"),
            height=50,
            corner_radius=0
        )
        self.randomize_btn.pack(pady=25, padx=40, fill="x")

        # Result Section
        self.result_output = ctk.CTkTextbox(
            self.main_frame, 
            width=550, 
            height=280, 
            fg_color="#0f0f0f",
            border_color="#00509d",
            border_width=1,
            font=ctk.CTkFont(family="Consolas", size=14),
            state="disabled"
        )
        self.result_output.pack(padx=40, pady=(10, 10))

        # Footer
        self.footer_label = ctk.CTkLabel(
            self.main_frame, 
            text="made by Swanic", 
            font=ctk.CTkFont(family="Mistral", size=32), 
            text_color="#a855f7"
        )
        self.footer_label.pack(side="bottom", pady=(10, 20))

    def generate_draft(self):
        raw_text = self.player_input.get("1.0", "end-1c")
        players = [p.strip() for p in raw_text.split("\n") if p.strip()]

        if not players:
            messagebox.showwarning("Empty List", "Please enter at least one player name.")
            return

        try:
            num_teams = int(self.team_count.get())
        except ValueError:
            messagebox.showerror("Error", "Invalid team count selected.")
            return

        if len(players) < num_teams:
            messagebox.showwarning("Not Enough Players", f"You need at least {num_teams} players for {num_teams} teams.")
            return

        random.shuffle(players)
        teams = [[] for _ in range(num_teams)]
        for i, player in enumerate(players):
            teams[i % num_teams].append(player)

        output_text = "╔══════════════════════════════════════╗\n"
        output_text += "║           SIEGE CIRCUIT DRAFT          ║\n"
        output_text += "╚══════════════════════════════════════╝\n\n"

        for i, team in enumerate(teams):
            output_text += f"▶ TEAM {i+1} ◀\n"
            for p in team:
                output_text += f" • {p}\n"
            output_text += "\n"

        output_text += "──────────────────────────────────────\n"
        output_text += "GLHF! Let the tournament begin."

        self.result_output.configure(state="normal")
        self.result_output.delete("1.0", "end")
        self.result_output.insert("1.0", output_text)
        self.result_output.configure(state="disabled")

class LoginWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Swanic Auth")
        self.geometry("400x500")
        self.resizable(False, False)
        self.configure(fg_color="#121212")
        
        # Header
        self.label = ctk.CTkLabel(
            self, 
            text="LICENSE REQUIRED", 
            font=ctk.CTkFont(family="Bahnschrift", size=24, weight="bold"),
            text_color="#f6c400"
        )
        self.label.pack(pady=(40, 20))
        
        self.info_label = ctk.CTkLabel(
            self, 
            text="Enter your lifetime access key below", 
            font=ctk.CTkFont(family="Bahnschrift", size=14),
            text_color="#ffffff"
        )
        self.info_label.pack(pady=(0, 30))

        # Input
        self.key_entry = ctk.CTkEntry(
            self, 
            placeholder_text="XXXX-XXXX-XXXX-XXXX",
            width=300,
            height=45,
            fg_color="#181818",
            border_color="#00509d",
            font=ctk.CTkFont(family="Consolas", size=16),
            justify="center"
        )
        self.key_entry.pack(pady=10)
        
        # Login Button
        self.login_btn = ctk.CTkButton(
            self, 
            text="VALIDATE KEY", 
            command=self.check_key,
            fg_color="#f6c400",
            hover_color="#e5b800",
            text_color="#000000",
            font=ctk.CTkFont(family="Bahnschrift", size=16, weight="bold"),
            height=45,
            width=300
        )
        self.login_btn.pack(pady=30)

        # Footer
        self.footer = ctk.CTkLabel(
            self, 
            text="made by Swanic", 
            font=ctk.CTkFont(family="Mistral", size=24), 
            text_color="#a855f7"
        )
        self.footer.pack(side="bottom", pady=20)

    def check_key(self):
        key = self.key_entry.get().strip()
        if key in VALID_KEYS:
            messagebox.showinfo("Success", "Access Granted! Welcome, Swanic user.")
            self.withdraw()
            self.main_app = SiegeDraftApp(self)
        else:
            messagebox.showerror("Error", "Invalid or expired license key.")

if __name__ == "__main__":
    app = LoginWindow()
    app.mainloop()
