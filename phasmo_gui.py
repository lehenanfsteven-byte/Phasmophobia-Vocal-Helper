import tkinter as tk
import speech_recognition as sr
import threading
from difflib import SequenceMatcher

# --- DONNÉES ---
phrases_structured = {
    "Patte de Singe": [
        ("I wish to see you", "Voir le fantôme"),
        ("I wish for activity", "Doubler l'activité"),
        ("I wish for knowledge", "Rayer une fausse preuve"),
        ("I wish to be sane", "Santé à 50%"),
        ("I wish for life", "Ressusciter un joueur"),
        ("I wish to be safe", "Débloquer cachette, casse lumière"),
        ("I wish to leave", "Déverrouiller porte pendant chasse"),
        ("I wish for sun", "Météo soleil"),
        ("I wish for rain", "Météo pluie"),
        ("I wish for snow", "Météo neige"),
        ("I wish for fog", "Météo brouillard"),
    ],
    "Spirit Box & Ouija": [
        ("Where are you?", "Où es-tu ?"),
        ("Are you here?", "Es-tu ici ?"),
        ("Are you close?", "Es-tu proche ?"),
        ("Is anyone here?", "Y a-t-il quelqu'un ?"),
        ("How old are you?", "Quel âge as-tu ?"),
        ("Are you old?", "Es-tu vieux ?"),
        ("Are you young?", "Es-tu jeune ?"),
        ("Are you a boy?", "Es-tu un garçon ?"),
        ("Are you a girl?", "Es-tu une fille ?"),
        ("What do you want?", "Que veux-tu ?"),
        ("Are you friendly?", "Es-tu amical ?"),
        ("Are you angry?", "Es-tu en colère ?"),
    ],
    "Planche Ouija (Excl)": [
        ("How did you die?", "Comment es-tu mort ?"),
        ("How long have you been dead?", "Mort depuis quand ?"),
        ("How many ghosts are in this room?", "Combien de fantômes ?"),
        ("What is your room?", "Quelle est ta pièce ?"),
        ("Hide and seek", "Cache-cache -> Chasse maudite !"),
    ],
    "Provocations": [
        ("Give us a sign", "Donne un signe"),
        ("Show yourself", "Montre-toi"),
        ("Do something", "Fais quelque chose"),
        ("Talk to me", "Parle-moi"),
        ("Open a door", "Ouvre une porte"),
        ("Turn on the light", "Allume la lumière"),
        ("Attack me", "Attaque-moi"),
        ("Kill me", "Tue-moi"),
    ],
}

# Toutes les phrases à plat pour le matching
all_phrases = []
for cat, phrases in phrases_structured.items():
    for english, french in phrases:
        all_phrases.append((english, french, cat))


# --- MATCHING ---
def similarity(a, b):
    a = a.lower().strip().rstrip("?.,!")
    b = b.lower().strip().rstrip("?.,!")
    return SequenceMatcher(None, a, b).ratio()

def find_best_match(spoken_text):
    """Retourne (phrase_anglaise, traduction, catégorie, score 0-100) ou None."""
    best_score = 0
    best_match = None
    spoken_clean = spoken_text.lower().strip()
    for english, french, cat in all_phrases:
        score = similarity(spoken_clean, english)
        # Bonus si tous les mots importants sont présents
        words_en = set(english.lower().rstrip("?.,!").split())
        words_sp = set(spoken_clean.split())
        overlap = len(words_en & words_sp) / max(len(words_en), 1)
        combined = (score * 0.6) + (overlap * 0.4)
        if combined > best_score:
            best_score = combined
            best_match = (english, french, cat)
    if best_match and best_score >= 0.35:
        return (*best_match, int(best_score * 100))
    return None


# --- AFFICHAGE ---
def update_recognition_display(spoken_text):
    """Met à jour le label vocal et tente un matching."""
    voice_label.config(text=f'🎤 Reconnu : "{spoken_text}"', fg="#ffcc00")

    match = find_best_match(spoken_text)
    if match:
        english, french, cat, score = match
        color = "#00ff88" if score >= 75 else "#ffaa00" if score >= 50 else "#ff6666"
        icon = "✅" if score >= 75 else "⚠️" if score >= 50 else "❌"
        match_label.config(
            text=f'{icon} [{cat}]  {english}  ({french})  — {score}%',
            fg=color
        )
    else:
        match_label.config(text="❓ Aucune phrase reconnue", fg="#888888")

    # Effacement automatique après 6 secondes
    if hasattr(update_recognition_display, "timer") and update_recognition_display.timer:
        root.after_cancel(update_recognition_display.timer)
    update_recognition_display.timer = root.after(6000, lambda: (
        voice_label.config(text="🎤 En écoute..."),
        match_label.config(text="")
    ))

update_recognition_display.timer = None


def listen_loop():
    """Boucle d'écoute en arrière-plan."""
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=1)
        root.after(0, lambda: voice_label.config(text="🎤 En écoute..."))
        while True:
            try:
                audio = recognizer.listen(source, timeout=3, phrase_time_limit=6)
                text = recognizer.recognize_google(audio, language="en-US")
                root.after(0, update_recognition_display, text)
            except sr.WaitTimeoutError:
                pass
            except sr.UnknownValueError:
                pass
            except Exception:
                pass


# --- AFFICHAGE CATÉGORIE ---
def afficher_texte(categorie):
    text_box.config(state=tk.NORMAL)
    text_box.delete("1.0", tk.END)
    for english, french in phrases_structured[categorie]:
        text_box.insert(tk.END, english, "phrase_en")
        text_box.insert(tk.END, f"  →  {french}\n", "phrase_fr")
    text_box.config(state=tk.DISABLED)


# --- GUI ---
root = tk.Tk()
root.title("Phasmo Vocal Helper")
root.geometry("500x620")
root.configure(bg="#1a1a2e")
root.attributes("-topmost", True)

# Titre
tk.Label(
    root,
    text="👻  Phasmo Vocal Helper",
    font=("Helvetica", 13, "bold"),
    bg="#1a1a2e", fg="#e0e0ff"
).pack(pady=(10, 4))

tk.Label(
    root,
    text="Parle en anglais — le script vérifie si ta phrase est correcte",
    font=("Helvetica", 9),
    bg="#1a1a2e", fg="#888888"
).pack(pady=(0, 8))

# Boutons catégories
frame_boutons = tk.Frame(root, bg="#1a1a2e")
frame_boutons.pack(fill=tk.X, padx=12)

colors = ["#4e4376", "#2b5876", "#1a472a", "#7b2d00"]
for i, categorie in enumerate(phrases_structured.keys()):
    c = colors[i % len(colors)]
    btn = tk.Button(
        frame_boutons, text=categorie,
        font=("Helvetica", 10, "bold"),
        bg=c, fg="#ffffff",
        activebackground="#666666", activeforeground="#ffffff",
        relief=tk.FLAT, cursor="hand2", padx=6, pady=4,
        command=lambda cat=categorie: afficher_texte(cat)
    )
    btn.pack(fill=tk.X, pady=2)

# Zone de texte des phrases
text_box = tk.Text(
    root, wrap=tk.WORD, font=("Consolas", 11),
    bg="#0f0f1a", fg="#00ff88", relief=tk.FLAT,
    padx=12, pady=10, height=10
)
text_box.pack(expand=True, fill=tk.BOTH, padx=12, pady=8)
text_box.tag_config("phrase_en", foreground="#00ff88", font=("Consolas", 11, "bold"))
text_box.tag_config("phrase_fr", foreground="#66aaff", font=("Consolas", 10))

# Séparateur
tk.Frame(root, bg="#333355", height=1).pack(fill=tk.X, padx=12)

# Zone reconnaissance vocale
frame_voice = tk.Frame(root, bg="#0d0d1f", pady=8)
frame_voice.pack(fill=tk.X, padx=12, pady=(6, 4))

voice_label = tk.Label(
    frame_voice,
    text="⏳ Initialisation du micro...",
    font=("Consolas", 10, "italic"),
    bg="#0d0d1f", fg="#ffcc00", wraplength=460, anchor="w", justify="left"
)
voice_label.pack(fill=tk.X, padx=8)

match_label = tk.Label(
    frame_voice,
    text="",
    font=("Consolas", 10, "bold"),
    bg="#0d0d1f", fg="#00ff88", wraplength=460, anchor="w", justify="left"
)
match_label.pack(fill=tk.X, padx=8, pady=(4, 2))

# Légende couleurs
legend = tk.Label(
    root,
    text="✅ ≥ 75% correct   ⚠️ 50–74% approximatif   ❌ < 50% mauvaise phrase",
    font=("Helvetica", 8),
    bg="#1a1a2e", fg="#555577"
)
legend.pack(pady=(0, 8))

# Texte d'accueil
text_box.insert(tk.END, "← Clique sur une catégorie pour voir les phrases\n\n", "phrase_fr")
text_box.insert(tk.END, "Puis parle en anglais !", "phrase_en")
text_box.config(state=tk.DISABLED)

# Thread micro
threading.Thread(target=listen_loop, daemon=True).start()

root.mainloop()
