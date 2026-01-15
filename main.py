import tkinter as tk
from tkinter import ttk, messagebox
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# =============================================
# DATA
# =============================================
TEXTS = [
    """Vědci odhadují, že ve vesmíru existuje více hvězd než všech zrnek písku na všech plážích Země.
Každá hvězda může mít vlastní planetární systém a některé planety mohou mít podmínky vhodné pro život.
Přesto lidstvo zatím prozkoumalo jen nepatrný zlomek kosmu.""",

    """V roce 1826 se v Londýně objevila první veřejná fotografie.
Byla tak nekvalitní, že na ní sotva rozeznali lidskou postavu, ale přesto znamenala začátek nové éry.
O několik desetiletí později už fotografie měnila způsob, jakým lidé vnímali svět.""",

    """Stromy mezi sebou komunikují pomocí podzemní sítě hub, které propojují jejich kořeny.
Přes tuto síť si předávají živiny, varovné signály i informace o prostředí.
Někteří vědci tuto síť nazývají ‚lesní internet‘."""
]

# =============================================
# ANALÝZA TEXTU
# =============================================
def analyze_text(text):
    words = text.split()
    clean = [w.strip(".,!?;:\"") for w in words]

    lengths = {}
    for w in clean:
        lengths[len(w)] = lengths.get(len(w), 0) + 1

    return {
        "word_count": len(clean),
        "titlecase": sum(1 for w in clean if w.istitle()),
        "uppercase": sum(1 for w in clean if w.isupper() and w.isalpha()),
        "lowercase": sum(1 for w in clean if w.islower()),
        "numeric": sum(1 for w in clean if w.isdigit()),
        "numeric_sum": sum(int(w) for w in clean if w.isdigit()),
        "lengths": lengths
    }

def clear_previous_results(event=None):
    # vypne výběr v comboboxu
    combo.set("")

    # smaže levý náhled textu
    text_preview.delete("1.0", tk.END)

    # smaže starou analýzu
    output_box.delete("1.0", tk.END)

    # smaže graf
    for widget in graph_frame.winfo_children():
        widget.destroy()

def clear_all():
    # vymazat vlastní text
    custom_text.delete("1.0", tk.END)

    # vymazat levý náhled
    text_preview.delete("1.0", tk.END)

    # vymazat výsledek analýzy
    output_box.delete("1.0", tk.END)

    # vymazat graf
    for widget in graph_frame.winfo_children():
        widget.destroy()

    # reset comboboxu
    combo.set("")

def highlight_widget(event):
    event.widget.config(highlightbackground="#4A6FA5", highlightcolor="#4A6FA5", highlightthickness=2)

def unhighlight_widget(event):
    event.widget.config(highlightthickness=0)

# =============================================
# GRAF
# =============================================
def show_graph(lengths):
    for widget in graph_frame.winfo_children():
        widget.destroy()

    fig = Figure(figsize=(3.5, 2.3), dpi=100)
    ax = fig.add_subplot(111)

    x = list(lengths.keys())
    y = list(lengths.values())

    ax.bar(x, y, color="#8BBEE8")
    ax.set_title("Délky slov", fontsize=10)
    ax.set_xlabel("Délka slova", fontsize=8)
    ax.set_ylabel("Počet", fontsize=8)
    ax.grid(True, alpha=0.3)
    ax.set_facecolor("#F5F7FA")

    canvas = FigureCanvasTkAgg(fig, master=graph_frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)

# =============================================
# FUNKCE ANALÝZY
# =============================================
def run_analysis():
    user_text = custom_text.get("1.0", tk.END).strip()

    if user_text:
        text = user_text
    else:
        text = TEXTS[combo.current()]

    if not text.strip():
        messagebox.showwarning("Varování", "Nebyl zadán žádný text.")
        return

    result = analyze_text(text)
    
    # průměrná délka věty
    import re
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]  # odstraníme prázdné

    sentence_count = len(sentences)

    if sentences:
        sentence_lengths = [len(s.split()) for s in sentences]
        avg_sentence_length = sum(sentence_lengths) / len(sentence_lengths)
    else:
        avg_sentence_length = 0


    # průměrná délka slova
    total_chars = sum(length * count for length, count in result["lengths"].items())
    avg_length = total_chars / result["word_count"] if result["word_count"] > 0 else 0

    # TOP 3 nejčastější délky slov
    sorted_lengths = sorted(result["lengths"].items(), key=lambda x: x[1], reverse=True)
    top3 = sorted_lengths[:3]
    
    show_graph(result["lengths"])

    output_box.delete("1.0", tk.END)
    output_box.insert(
        "1.0",
        f"Počet slov: {result['word_count']}\n"
        f"Slova začínající velkým písmenem: {result['titlecase']}\n"
        f"Slova psaná velkými písmeny: {result['uppercase']}\n"
        f"Slova psaná malými písmeny: {result['lowercase']}\n"
        f"Číselné hodnoty: {result['numeric']}\n"
        f"Součet čísel: {result['numeric_sum']}\n"
        f"Nejčastější délky slov: {', '.join(f'{length} znaků ({count}×)' for length, count in top3)}\n"
        f"Průměrná délka slova: {avg_length:.2f}\n"
        f"Průměrná délka věty: {avg_sentence_length:.2f} slov\n"
        f"Počet vět: {sentence_count}\n"
    )

# =============================================
# GUI
# =============================================
root = tk.Tk()
root.title("Textový analyzátor")
root.geometry("1200x750")
root.configure(bg="#F5F7FA")

# Globální font – tuple kvůli Pythonu 3.13
root.option_add("*Font", ("Arial", 10))

style = ttk.Style()
style.theme_use("default")

# Základní barvy pro ttk
style.configure("TFrame", background="#F5F7FA")
style.configure("TLabel", background="#F5F7FA", foreground="#1F2933")
style.configure("TButton", padding=5)
style.map("TButton",
          background=[("active", "#A7C7E7")])

# Hlavní nadpis
title_label = tk.Label(
    root,
    text="Textový analyzátor",
    font=("Arial", 16, "bold"),
    fg="#4A6FA5",
    bg="#F5F7FA",
    anchor="w",
    padx=10,
    pady=10
)
title_label.pack(fill="x")

ttk.Separator(root, orient="horizontal").pack(fill="x")

# Hlavní rámec – dva sloupce
main = ttk.Frame(root)
main.pack(fill="both", expand=True, padx=15, pady=15)

left = ttk.Frame(main)
left.grid(row=0, column=0, sticky="nsew", padx=(0, 15))

right = ttk.Frame(main)
right.grid(row=0, column=1, sticky="nsew")

main.columnconfigure(0, weight=1)
main.columnconfigure(1, weight=1)
main.rowconfigure(0, weight=1)

# ---------------- LEVÁ STRANA ----------------
label = ttk.Label(left, text="Vyber text k analýze:", font=("Arial", 11, "bold"))
label.pack(anchor="w", pady=(0, 5))

combo = ttk.Combobox(left, values=["Text 1", "Text 2", "Text 3"], state="readonly")
combo.current(0)
combo.pack(anchor="w", pady=5, fill="x")

text_preview = tk.Text(
    left,
    height=8,
    width=60,
    bd=1,
    relief="solid",
    highlightthickness=0
)
text_preview.pack(pady=5, fill="x")
text_preview.bind("<FocusIn>", highlight_widget)
text_preview.bind("<FocusOut>", unhighlight_widget)

def show_text():
    # pokud je vyplněný vlastní text, upozorníme uživatele
    if custom_text.get("1.0", tk.END).strip():
        messagebox.showinfo(
            "Upozornění",
            "Pro výběr předpřipraveného textu nejprve smažte vlastní text."
        )
        return

    # jinak zobrazíme vybraný text
    text = TEXTS[combo.current()]
    clean = "\n".join(line.strip() for line in text.splitlines())
    text_preview.delete("1.0", tk.END)
    text_preview.insert("1.0", clean)

btns = ttk.Frame(left)
btns.pack(pady=5, anchor="w")
clear_btn = tk.Button(
    btns,
    text="Vymazat vše",
    bg="#E8B4B8",
    relief="flat",
    command=clear_all
)
clear_btn.grid(row=0, column=2, padx=5)


show_btn = tk.Button(
    btns,
    text="Zobrazit text",
    bg="#D9E4F2",
    relief="flat",
    command=show_text
)
show_btn.grid(row=0, column=0, padx=5)

analyze_btn = tk.Button(
    btns,
    text="Analyzovat",
    bg="#A7C7E7",
    relief="flat",
    command=run_analysis
)
analyze_btn.grid(row=0, column=1, padx=5)

output_label = ttk.Label(left, text="Výsledek analýzy:", font=("Arial", 11, "bold"))
output_label.pack(anchor="w", pady=(10, 5))

output_box = tk.Text(
    left,
    height=10,
    width=60,
    bd=1,
    relief="solid",
    highlightthickness=0
)
output_box.pack(pady=5, fill="x")

# ---------------- PRAVÁ STRANA ----------------
custom_label = ttk.Label(right, text="Vlastní text:", font=("Arial", 11, "bold"))
custom_label.pack(anchor="w", pady=(0, 5))

custom_text = tk.Text(
    right,
    height=10,
    width=60,
    bd=1,
    relief="solid",
    highlightthickness=0,
    wrap="word"
)
custom_text.pack(pady=5, fill="x")
custom_text.bind("<KeyRelease>", clear_previous_results)
custom_text.bind("<FocusIn>", highlight_widget)
custom_text.bind("<FocusOut>", unhighlight_widget)


ttk.Separator(right, orient="horizontal").pack(fill="x", pady=10)

graph_label = ttk.Label(right, text="Graf délek slov:", font=("Arial", 11, "bold"))
graph_label.pack(anchor="w", pady=(0, 5))

graph_frame = ttk.Frame(right)
graph_frame.pack(fill="both", expand=True)
graph_frame.pack_propagate(False)

root.mainloop()