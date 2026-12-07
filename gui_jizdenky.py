import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime
from tkcalendar import DateEntry
from pathlib import Path
import subprocess
import sys
import shutil
from tkinter import filedialog, messagebox

import database_jizdenky as database

def start(root):
    home = ttk.Frame(root, padding=10, style='Jizd.TFrame')
    home.pack(fill='both', expand=True)

    # Tlačítka přidání jízdenek

    ttk.Label(
        home,
        style='Jizd.TLabel',
        text='Přidat jízdenku:',
        font=('Arial', 20, 'bold')
    ).pack(pady=(20, 15))

    buttons = ttk.Frame(home, style='Jizd.TFrame')
    buttons.pack()

    ttk.Button(
        buttons,
        text='Přidat časovou jízdenku',
        style='Jizd.TButton',
        width=25,
        command=lambda: pridat_casovou(root, seznam=seznam2, home=home)
    ).pack(side='bottom', padx=5, pady=5)

    ttk.Button(
        buttons,
        text='Přidat jednorázovou jízdenku',
        width=25,
        style='Jizd.TButton',
        command=lambda: pridat_jednorazovou(root, seznam=seznam, home=home)
    ).pack(side='top', padx=5, pady=5)

    # Tabulky s jízdenkami

    ttk.Label(
        home,
        style='Jizd.TLabel',
        text='Jízdenky',
        font=('Arial', 20, 'bold')
    ).pack(pady=(40, 25))

    seznam = ttk.Treeview(
        home,
        columns=('dopravce', 'datum', 'kam', 'místo'),
        show='headings'
    )

    seznam.column('dopravce', width=90, anchor='center', stretch=False)
    seznam.column('datum', width=160, stretch=False)
    seznam.column('kam', width=120, stretch=False)
    seznam.column('místo', width=90, anchor='center', stretch=False)

    seznam.heading('dopravce', text='dopravce')
    seznam.heading('datum', text='datum')
    seznam.heading('kam', text='cíl')
    seznam.heading('místo', text='místo')

    for jizdenka in database.get_jednorazove():
        seznam.insert('','end', iid=str(jizdenka[0]),
            values=(
                jizdenka[1],
                f'{datetime.strptime(jizdenka[2], "%Y-%m-%d").strftime("%d. %m. %Y")}    {jizdenka[3]}',
                jizdenka[5], jizdenka[7]
            ))

    seznam.pack()

    ttk.Label(
        home,
        style='Jizd.TLabel',
        text='Časové jízdenky',
        font=('Arial', 20, 'bold')
    ).pack(pady=(40, 25))

    seznam2 = ttk.Treeview(
        home,
        columns=('dopravce', 'zacatek', 'konec', 'zony'),
        show='headings'
    )

    seznam2.column('dopravce', width=75, anchor='center', stretch=False)
    seznam2.column('zacatek', width=150, stretch=False)
    seznam2.column('konec', width=150, stretch=False)
    seznam2.column('zony', width=100, stretch=False)

    seznam2.heading('dopravce', text='dopravce')
    seznam2.heading('zacatek', text='začátek')
    seznam2.heading('konec', text='konec')
    seznam2.heading('zony', text='zóny')

    for jizdenka in database.get_casove():
        seznam2.insert('', 'end', iid=str(jizdenka[0]), values=(
            jizdenka[1], f'{datetime.strptime(jizdenka[2], "%Y-%m-%d").strftime("%d. %m. %Y")}    {jizdenka[3]}', f'{datetime.strptime(jizdenka[4], "%Y-%m-%d").strftime("%d. %m. %Y")}    {jizdenka[5]}', jizdenka[6]))

    seznam2.pack()

    seznam.bind('<Double-1>', lambda event: detail_jednorazova(root, seznam, home))
    seznam2.bind('<Double-1>', lambda event: detail_casova(root, seznam2, home))

def detail_jednorazova(parent, seznam, home):
    vybrane = seznam.selection()
    if not vybrane:
        return

    id = int(vybrane[0])
    jizdenka = database.get_jednorazova(id)

    gui_style = ttk.Style()
    gui_style.configure('Ticket.TButton', background='slate gray', font=('Arial', 14))
    gui_style.configure('Ticket.TFrame', background='light blue')
    gui_style.configure('Ticket.TLabel', background='light blue', font=('Arial', 12))

    home.pack_forget()
    detail = ttk.Frame(parent, padding=20, style='Ticket.TFrame')
    detail.pack(fill='both', expand=True)

    ttk.Label(
        detail,
        text='Detail jednorázové jízdenky',
        style='Ticket.TLabel',
        font=('Arial', 20, 'bold')
    ).pack(pady=(10, 25))

    udaje = [
        ('Dopravce', jizdenka[1]),
        ('Datum', datetime.strptime(jizdenka[2], '%Y-%m-%d').strftime('%d. %m. %Y')),
        ('Čas odjezdu', jizdenka[3]),
        ('Odkud', jizdenka[4]),
        ('Kam', jizdenka[5]),
        ('Vlak', jizdenka[6]),
        ('Místo', jizdenka[7] or '—'),
        ('Doklad', jizdenka[8] or '—')
    ]

    for popisek, hodnota in udaje[:-2]:
        ttk.Label(
            detail,
            text=f'{popisek}: {hodnota}',
            style='Ticket.TLabel',
            font=('Arial', 16),
            wraplength=440
        ).pack(anchor='w', pady=6)

    doklad = jizdenka[8]

    def zobrazit_doklad():
        if not doklad:
            messagebox.showinfo('Doklad', 'Tato jízdenka nemá přiložený doklad.')
            return

        cesta = Path(doklad)

        if not cesta.is_file():
            messagebox.showerror('Chyba dokladu', 'Soubor neexistuje.')
            return

        if cesta.suffix.lower() not in ('.png', '.pdf'):
            messagebox.showerror('Chyba dokladu', 'Nepodporovaný formát souboru.')
            return

        try:
            if sys.platform.startswith('linux'):
                subprocess.Popen(['xdg-open', str(cesta)])
            elif sys.platform == 'win32':
                import os
                os.startfile(cesta)
            elif sys.platform == 'darwin':
                subprocess.Popen(['open', str(cesta)])
            else:
                messagebox.showerror('Chyba dokladu', 'Tento systém není podporován.')
        except OSError as chyba:
            messagebox.showerror('Chyba dokladu', str(chyba))

    ttk.Label(
        detail,
        text=f'Doklad: {Path(doklad).name}' if doklad else 'Doklad: žádný',
        style='Ticket.TLabel',
        font=('Arial', 16),
        wraplength=440
    ).pack(anchor='w', pady=6)

    if doklad:
        ttk.Button(
            detail,
            text='Zobrazit doklad',
            style='Ticket.TButton',
            command=zobrazit_doklad
        ).pack(anchor='w', pady=6)

    buttons = ttk.Frame(detail, style='Ticket.TFrame')
    buttons.pack(side='bottom', fill='x', pady=(25, 0))

    def zpet():
        detail.destroy()
        home.pack(fill='both', expand=True)

    def upravit():
        detail.destroy()
        pridat_jednorazovou(parent, id, seznam, home)

    def smazat():
        seznam.selection_set(str(id))
        smazat_jednorazovou(seznam)
        if not seznam.exists(str(id)):
            detail.destroy()
            home.pack(fill='both', expand=True)

    ttk.Button(
        buttons, text='Zpět', style='Ticket.TButton', command=zpet
    ).pack(side='left', padx=5)

    ttk.Button(
        buttons, text='Smazat', style='Ticket.TButton', command=smazat
    ).pack(side='right', padx=5)

    ttk.Button(
        buttons, text='Upravit', style='Ticket.TButton', command=upravit
    ).pack(side='right', padx=5)

def detail_casova(parent, seznam, home):
    vybrane = seznam.selection()
    if not vybrane:
        return

    id = int(vybrane[0])
    jizdenka = database.get_casova(id)

    gui_style = ttk.Style()
    gui_style.configure('Ticket.TButton', background='slate gray', font=('Arial', 14))
    gui_style.configure('Ticket.TFrame', background='light blue')
    gui_style.configure('Ticket.TLabel', background='light blue', font=('Arial', 12))

    home.pack_forget()
    detail = ttk.Frame(parent, padding=20, style='Ticket.TFrame')
    detail.pack(fill='both', expand=True)

    ttk.Label(
        detail,
        text='Detail časové jízdenky',
        style='Ticket.TLabel',
        font=('Arial', 20, 'bold')
    ).pack(pady=(10, 25))

    udaje = [
        ('IDS', jizdenka[1]),
        ('Datum od', datetime.strptime(jizdenka[2], '%Y-%m-%d').strftime('%d. %m. %Y')),
        ('Čas od', jizdenka[3]),
        ('Datum do', datetime.strptime(jizdenka[4], '%Y-%m-%d').strftime('%d. %m. %Y')),
        ('Čas do', jizdenka[5]),
        ('Zóny', jizdenka[6] or '—'),
        ('Doklad', jizdenka[7] or '—')
    ]

    for popisek, hodnota in udaje[:-2]:
        ttk.Label(
            detail,
            text=f'{popisek}: {hodnota}',
            style='Ticket.TLabel',
            font=('Arial', 16),
            wraplength=440
        ).pack(anchor='w', pady=6)

    doklad = jizdenka[7]

    def zobrazit_doklad():
        if not doklad:
            messagebox.showinfo('Doklad', 'Tato jízdenka nemá přiložený doklad.')
            return

        cesta = Path(doklad)

        if not cesta.is_file():
            messagebox.showerror('Chyba dokladu', 'Soubor neexistuje.')
            return

        if cesta.suffix.lower() not in ('.png', '.pdf'):
            messagebox.showerror('Chyba dokladu', 'Nepodporovaný formát souboru.')
            return

        try:
            if sys.platform.startswith('linux'):
                subprocess.Popen(['xdg-open', str(cesta)])
            elif sys.platform == 'win32':
                import os
                os.startfile(cesta)
            elif sys.platform == 'darwin':
                subprocess.Popen(['open', str(cesta)])
            else:
                messagebox.showerror('Chyba dokladu', 'Tento systém není podporován.')
        except OSError as chyba:
            messagebox.showerror('Chyba dokladu', str(chyba))

    ttk.Label(
        detail,
        text=f'Doklad: {Path(doklad).name}' if doklad else 'Doklad: žádný',
        style='Ticket.TLabel',
        font=('Arial', 16),
        wraplength=440
    ).pack(anchor='w', pady=6)

    if doklad:
        ttk.Button(
            detail,
            text='Zobrazit doklad',
            style='Ticket.TButton',
            command=zobrazit_doklad
        ).pack(anchor='w', pady=6)

    buttons = ttk.Frame(detail, style='Ticket.TFrame')
    buttons.pack(side='bottom', fill='x', pady=(25, 0))

    def zpet():
        detail.destroy()
        home.pack(fill='both', expand=True)

    def upravit():
        detail.destroy()
        pridat_casovou(parent, id, seznam, home)

    def smazat():
        seznam.selection_set(str(id))
        smazat_casovou(seznam)
        if not seznam.exists(str(id)):
            detail.destroy()
            home.pack(fill='both', expand=True)

    ttk.Button(
        buttons, text='Zpět', style='Ticket.TButton', command=zpet
    ).pack(side='left', padx=5)

    ttk.Button(
        buttons, text='Smazat', style='Ticket.TButton', command=smazat
    ).pack(side='right', padx=5)

    ttk.Button(
        buttons, text='Upravit', style='Ticket.TButton', command=upravit
    ).pack(side='right', padx=5)

def _sprav_doklad(ticket_id, puvodni_doklad, vybrany_doklad, odebrat_doklad):
    slozka = Path(__file__).parent / "attachments"

    def odstranit_stary():
        if puvodni_doklad:
            stary = Path(puvodni_doklad)
            if not stary.is_absolute():
                stary = Path(__file__).parent / stary
            if stary.exists():
                stary.unlink()

    if vybrany_doklad:
        zdroj = Path(vybrany_doklad)
        if zdroj.suffix.lower() not in (".png", ".pdf"):
            raise ValueError("Povolené formáty dokladu jsou PNG a PDF.")
        slozka.mkdir(parents=True, exist_ok=True)
        cil = slozka / f"{ticket_id}{zdroj.suffix.lower()}"
        if zdroj.resolve() != cil.resolve():
            shutil.copy2(zdroj, cil)
        if puvodni_doklad:
            stary = Path(puvodni_doklad)
            if not stary.is_absolute():
                stary = Path(__file__).parent / stary
            if stary.exists() and stary.resolve() != cil.resolve():
                stary.unlink()
        return str(Path("attachments") / cil.name)

    if odebrat_doklad:
        odstranit_stary()
        return None
    return puvodni_doklad


def pridat_jednorazovou(parent, id=None, seznam=None, home=None):
    jizdenka = database.get_jednorazova(id) if id is not None else None

    # Vzhled

    if home is not None:
        home.pack_forget()

    okno = ttk.Frame(parent, style='Ticket.TFrame')
    okno.pack(fill='both', expand=True)

    gui_style = ttk.Style()
    gui_style.configure('Ticket.TButton', background='slate gray', font=('Arial', 14))
    gui_style.configure('Ticket.TFrame', background='light blue')
    gui_style.configure('Ticket.TLabel', background='light blue', font=('Arial', 12))

    frame = ttk.Frame(
        okno,
        padding=20,
        style='Ticket.TFrame'
    )
    frame.pack(fill='both', expand=True)

    ttk.Label(
        frame,
        text=(
            'Upravit jednorázovou jízdenku'
            if id is not None
            else 'Přidat jednorázovou jízdenku'
        ),
        style='Ticket.TLabel',
        font=('Arial', 18, 'bold')
    ).pack(pady=(10, 25))

    # Zadání informací

    ttk.Label(
        frame,
        text='Dopravce:',
        style='Ticket.TLabel'
    ).pack(anchor='w')

    dopravce = ttk.Combobox(
        frame,
        values=['ČD', 'Regiojet', 'Leoexpres', 'Arriva', 'Jiný'],
        state='readonly'
    )
    dopravce.current(0)
    dopravce.pack(fill='x', pady=(2, 10))

    ttk.Label(
        frame,
        text='Datum:',
        style='Ticket.TLabel'
    ).pack(anchor='w')

    datum = DateEntry(
        frame,
        date_pattern='yyyy-mm-dd'
    )
    datum.pack(fill='x', pady=(2, 10))

    ttk.Label(
        frame,
        text='Čas odjezdu:',
        style='Ticket.TLabel'
    ).pack(anchor='w')

    cas_od = ttk.Entry(frame)
    cas_od.pack(fill='x', pady=(2, 10))

    ttk.Label(
        frame,
        text='Odkud:',
        style='Ticket.TLabel'
    ).pack(anchor='w')

    odkud = ttk.Entry(frame)
    odkud.pack(fill='x', pady=(2, 10))

    ttk.Label(
        frame,
        text='Kam:',
        style='Ticket.TLabel'
    ).pack(anchor='w')

    kam = ttk.Entry(frame)
    kam.pack(fill='x', pady=(2, 10))

    ttk.Label(
        frame,
        text='Vlak:',
        style='Ticket.TLabel'
    ).pack(anchor='w')

    vlak = ttk.Entry(frame)
    vlak.pack(fill='x', pady=(2, 10))

    ttk.Label(
        frame,
        text='Místo:',
        style='Ticket.TLabel'
    ).pack(anchor='w')

    misto = ttk.Entry(frame)
    misto.pack(fill='x', pady=(2, 10))

    ttk.Label(
        frame,
        text='Doklad:',
        style='Ticket.TLabel'
    ).pack(anchor='w')

    puvodni_doklad = jizdenka[8] if jizdenka is not None else None
    vybrany_doklad = [None]
    odebrat_doklad = [False]

    doklad_label = ttk.Label(
        frame,
        text=f"Doklad: {Path(puvodni_doklad).name}" if puvodni_doklad else "Doklad: žádný",
        style='Ticket.TLabel'
    )
    doklad_label.pack(anchor='w', pady=(2, 5))

    def vybrat_doklad():
        cesta = filedialog.askopenfilename(
            parent=parent.winfo_toplevel(),
            title='Vybrat doklad',
            filetypes=[('Doklady PNG/PDF', '*.png *.pdf'), ('PNG', '*.png'), ('PDF', '*.pdf')]
        )
        if cesta:
            vybrany_doklad[0] = cesta
            odebrat_doklad[0] = False
            doklad_label.config(text=f'Doklad: {Path(cesta).name}')

    def odebrat_doklad_z_formulare():
        vybrany_doklad[0] = None
        odebrat_doklad[0] = True
        doklad_label.config(text='Doklad: žádný')

    doklad_buttons = ttk.Frame(frame, style='Ticket.TFrame')
    doklad_buttons.pack(fill='x', pady=(0, 10))

    ttk.Button(
        doklad_buttons, text='Vybrat soubor', style='Ticket.TButton',
        command=vybrat_doklad
    ).pack(side='left', padx=(0, 5))

    ttk.Button(
        doklad_buttons, text='Odebrat doklad', style='Ticket.TButton',
        command=odebrat_doklad_z_formulare
    ).pack(side='left')

    if jizdenka is not None:
        dopravce.set(jizdenka[1])
        datum.set_date(datetime.strptime(jizdenka[2], '%Y-%m-%d').date())
        cas_od.insert(0, jizdenka[3])
        odkud.insert(0, jizdenka[4])
        kam.insert(0, jizdenka[5])
        vlak.insert(0, jizdenka[6])

        if jizdenka[7] is not None:
            misto.insert(0, jizdenka[7])

    # Potvrzení/zrušení

    buttons = ttk.Frame(frame, style='Ticket.TFrame')
    buttons.pack(fill='x', pady=(25, 0))

    def zrusit():
        okno.destroy()
        if home is not None:
            home.pack(fill='both', expand=True)

    def ulozit():
        if not all([
            dopravce.get(),
            datum.get(),
            cas_od.get(),
            odkud.get(),
            kam.get(),
            vlak.get()
        ]):
            return

        try:
            datetime.strptime(datum.get(), '%Y-%m-%d')
        except ValueError:
            return

        try:
            datetime.strptime(cas_od.get(), '%H:%M')
        except ValueError:
            return

        if id is None:
            nove_id = database.pridat_jednorazovou(
                dopravce.get(),
                datum.get(),
                cas_od.get(),
                odkud.get(),
                kam.get(),
                vlak.get(),
                misto.get() or None,
                None
            )

            try:
                doklad_cesta = _sprav_doklad(
                    nove_id, None, vybrany_doklad[0], odebrat_doklad[0]
                )
            except (OSError, ValueError) as chyba:
                database.smazat_jednorazovou(nove_id)
                messagebox.showerror('Chyba dokladu', str(chyba))
                return

            database.upravit_jednorazovou(
                nove_id, dopravce.get(), datum.get(), cas_od.get(),
                odkud.get(), kam.get(), vlak.get(), misto.get() or None,
                doklad_cesta
            )

            if seznam is not None:
                seznam.insert(
                    '',
                    'end',
                    iid=str(nove_id),
                    values=(
                        dopravce.get(),
                        f'{datetime.strptime(datum.get(), "%Y-%m-%d").strftime("%d. %m. %Y")}    {cas_od.get()}',
                        kam.get(),
                        misto.get()
                    )
                )
        else:
            try:
                doklad_cesta = _sprav_doklad(
                    id, puvodni_doklad, vybrany_doklad[0], odebrat_doklad[0]
                )
            except (OSError, ValueError) as chyba:
                messagebox.showerror('Chyba dokladu', str(chyba))
                return

            database.upravit_jednorazovou(
                id, dopravce.get(), datum.get(), cas_od.get(),
                odkud.get(), kam.get(), vlak.get(), misto.get() or None,
                doklad_cesta
            )

            if seznam is not None:
                seznam.item(
                    str(id),
                    values=(
                        dopravce.get(),
                        f'{datetime.strptime(datum.get(), "%Y-%m-%d").strftime("%d. %m. %Y")}    {cas_od.get()}',
                        kam.get(),
                        misto.get()
                    )
                )

        okno.destroy()
        if home is not None:
            home.pack(fill='both', expand=True)

    ttk.Button(
        buttons,
        style='Ticket.TButton',
        text='Zrušit',
        command=zrusit
    ).pack(side='left', padx=5)

    ttk.Button(
        buttons,
        style='Ticket.TButton',
        text='Uložit změny' if id is not None else 'Uložit',
        command=ulozit
    ).pack(side='right', padx=5)

def pridat_casovou(parent, id=None, seznam=None, home=None):
    jizdenka = database.get_casova(id) if id is not None else None

    # Vzhled

    if home is not None:
        home.pack_forget()

    okno = ttk.Frame(parent, style='Ticket.TFrame')
    okno.pack(fill='both', expand=True)

    gui_style = ttk.Style()
    gui_style.configure('Ticket.TButton', background='slate gray', font=('Arial', 14))
    gui_style.configure('Ticket.TFrame', background='light blue')
    gui_style.configure('Ticket.TLabel', background='light blue', font=('Arial', 12))

    frame = ttk.Frame(
        okno,
        padding=20,
        style='Ticket.TFrame'
    )
    frame.pack(fill='both', expand=True)

    ttk.Label(
        frame,
        text=(
            'Upravit časovou jízdenku'
            if id is not None
            else 'Přidat časovou jízdenku'
        ),
        style='Ticket.TLabel',
        font=('Arial', 18, 'bold')
    ).pack(pady=(10, 25))

    # Zadání informací

    ttk.Label(
        frame,
        text='IDS:',
        style='Ticket.TLabel'
    ).pack(anchor='w')

    dopravce = ttk.Combobox(
        frame,
        values=['PID', 'jiný'],
        state='readonly'
    )
    dopravce.current(0)
    dopravce.pack(fill='x', pady=(2, 10))

    ttk.Label(
        frame,
        text='Datum od:',
        style='Ticket.TLabel'
    ).pack(anchor='w')

    datum_od = DateEntry(
        frame,
        date_pattern='yyyy-mm-dd'
    )
    datum_od.pack(fill='x', pady=(2, 10))

    ttk.Label(
        frame,
        text='Čas od:',
        style='Ticket.TLabel'
    ).pack(anchor='w')

    cas_od = ttk.Entry(frame)
    cas_od.pack(fill='x', pady=(2, 10))

    ttk.Label(
        frame,
        text='Datum do:',
        style='Ticket.TLabel'
    ).pack(anchor='w')

    datum_do = DateEntry(
        frame,
        date_pattern='yyyy-mm-dd'
    )
    datum_do.pack(fill='x', pady=(2, 10))

    ttk.Label(
        frame,
        text='Čas do:',
        style='Ticket.TLabel'
    ).pack(anchor='w')

    cas_do = ttk.Entry(frame)
    cas_do.pack(fill='x', pady=(2, 10))

    ttk.Label(
        frame,
        text='Zóny:',
        style='Ticket.TLabel'
    ).pack(anchor='w')

    zony = ttk.Entry(frame)
    zony.pack(fill='x', pady=(2, 10))

    ttk.Label(
        frame,
        text='Doklad:',
        style='Ticket.TLabel'
    ).pack(anchor='w')

    puvodni_doklad = jizdenka[7] if jizdenka is not None else None
    vybrany_doklad = [None]
    odebrat_doklad = [False]

    doklad_label = ttk.Label(
        frame,
        text=f"Doklad: {Path(puvodni_doklad).name}" if puvodni_doklad else "Doklad: žádný",
        style='Ticket.TLabel'
    )
    doklad_label.pack(anchor='w', pady=(2, 5))

    def vybrat_doklad():
        cesta = filedialog.askopenfilename(
            parent=parent.winfo_toplevel(),
            title='Vybrat doklad',
            filetypes=[('Doklady PNG/PDF', '*.png *.pdf'), ('PNG', '*.png'), ('PDF', '*.pdf')]
        )
        if cesta:
            vybrany_doklad[0] = cesta
            odebrat_doklad[0] = False
            doklad_label.config(text=f'Doklad: {Path(cesta).name}')

    def odebrat_doklad_z_formulare():
        vybrany_doklad[0] = None
        odebrat_doklad[0] = True
        doklad_label.config(text='Doklad: žádný')

    doklad_buttons = ttk.Frame(frame, style='Ticket.TFrame')
    doklad_buttons.pack(fill='x', pady=(0, 10))

    ttk.Button(
        doklad_buttons, text='Vybrat soubor', style='Ticket.TButton',
        command=vybrat_doklad
    ).pack(side='left', padx=(0, 5))

    ttk.Button(
        doklad_buttons, text='Odebrat doklad', style='Ticket.TButton',
        command=odebrat_doklad_z_formulare
    ).pack(side='left')

    if jizdenka is not None:
        dopravce.set(jizdenka[1])
        datum_od.set_date(datetime.strptime(jizdenka[2], '%Y-%m-%d').date())
        cas_od.insert(0, jizdenka[3])
        datum_do.set_date(datetime.strptime(jizdenka[4], '%Y-%m-%d').date())
        cas_do.insert(0, jizdenka[5])

        if jizdenka[6] is not None:
            zony.insert(0, jizdenka[6])

    # Potvrzení/zrušení

    buttons = ttk.Frame(frame, style='Ticket.TFrame')
    buttons.pack(fill='x', pady=(25, 0))

    def zrusit():
        okno.destroy()
        if home is not None:
            home.pack(fill='both', expand=True)

    def ulozit():
        if not all([
            dopravce.get(),
            datum_od.get(),
            cas_od.get(),
            datum_do.get(),
            cas_do.get(),
            zony.get()
        ]):
            return

        try:
            datetime.strptime(datum_od.get(), '%Y-%m-%d')
            datetime.strptime(datum_do.get(), '%Y-%m-%d')
        except ValueError:
            return

        try:
            datetime.strptime(cas_od.get(), '%H:%M')
            datetime.strptime(cas_do.get(), '%H:%M')
        except ValueError:
            return

        if id is None:
            nove_id = database.pridat_casovou(
                dopravce.get(),
                datum_od.get(),
                cas_od.get(),
                datum_do.get(),
                cas_do.get(),
                zony.get() or None,
                None
            )

            try:
                doklad_cesta = _sprav_doklad(
                    nove_id, None, vybrany_doklad[0], odebrat_doklad[0]
                )
            except (OSError, ValueError) as chyba:
                database.smazat_casovou(nove_id)
                messagebox.showerror('Chyba dokladu', str(chyba))
                return

            database.upravit_casovou(
                nove_id, dopravce.get(), datum_od.get(), cas_od.get(),
                datum_do.get(), cas_do.get(), zony.get() or None, doklad_cesta
            )

            if seznam is not None:
                seznam.insert(
                    '',
                    'end',
                    iid=str(nove_id),
                    values=(
                        dopravce.get(),
                        f'{datetime.strptime(datum_od.get(), "%Y-%m-%d").strftime("%d. %m. %Y")}    {cas_od.get()}',
                        f'{datetime.strptime(datum_do.get(), "%Y-%m-%d").strftime("%d. %m. %Y")}    {cas_do.get()}',
                        zony.get()
                    )
                )
        else:
            try:
                doklad_cesta = _sprav_doklad(
                    id, puvodni_doklad, vybrany_doklad[0], odebrat_doklad[0]
                )
            except (OSError, ValueError) as chyba:
                messagebox.showerror('Chyba dokladu', str(chyba))
                return

            database.upravit_casovou(
                id, dopravce.get(), datum_od.get(), cas_od.get(),
                datum_do.get(), cas_do.get(), zony.get() or None, doklad_cesta
            )

            if seznam is not None:
                seznam.item(
                    str(id),
                    values=(
                        dopravce.get(),
                        f'{datetime.strptime(datum_od.get(), "%Y-%m-%d").strftime("%d. %m. %Y")}    {cas_od.get()}',
                        f'{datetime.strptime(datum_do.get(), "%Y-%m-%d").strftime("%d. %m. %Y")}    {cas_do.get()}',
                        zony.get()
                    )
                )

        okno.destroy()
        if home is not None:
            home.pack(fill='both', expand=True)

    ttk.Button(
        buttons,
        style='Ticket.TButton',
        text='Zrušit',
        command=zrusit
    ).pack(side='left', padx=5)

    ttk.Button(
        buttons,
        style='Ticket.TButton',
        text='Uložit změny' if id is not None else 'Uložit',
        command=ulozit
    ).pack(side='right', padx=5)

def smazat_jednorazovou(seznam):
    vybrane = seznam.selection()

    if not vybrane:
        return

    id = int(vybrane[0])

    if not messagebox.askyesno(
        'Smazat jízdenku',
        'Opravdu chcete tuto jízdenku smazat?'
    ):
        return

    jizdenka = database.get_jednorazova(id)
    doklad = jizdenka[8] if jizdenka is not None else None

    if doklad:
        try:
            Path(doklad).unlink(missing_ok=True)
        except OSError as chyba:
            messagebox.showerror('Chyba při mazání dokladu', str(chyba))
            return

    database.smazat_jednorazovou(id)
    seznam.delete(vybrane[0])

def smazat_casovou(seznam):
    vybrane = seznam.selection()

    if not vybrane:
        return

    id = int(vybrane[0])

    if not messagebox.askyesno(
        'Smazat jízdenku',
        'Opravdu chcete tuto jízdenku smazat?'
    ):
        return

    jizdenka = database.get_casova(id)
    doklad = jizdenka[7] if jizdenka is not None else None

    if doklad:
        try:
            Path(doklad).unlink(missing_ok=True)
        except OSError as chyba:
            messagebox.showerror('Chyba při mazání dokladu', str(chyba))
            return

    database.smazat_casovou(id)
    seznam.delete(vybrane[0])