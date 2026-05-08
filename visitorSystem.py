import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import mysql.connector
import csv

# =========================================================
# COLOR PALETTE
# =========================================================
C = {
    'bg':       '#0F1117',
    'surface':  '#161A23',
    'card':     '#1E2333',
    'border':   '#2A3150',
    'accent':   '#5B6EF5',
    'accent2':  '#38D9A9',
    'warn':     '#F4A923',
    'danger':   '#F05252',
    'text':     '#E8EAF0',
    'subtext':  '#9CA3AF',
    'white':    '#FFFFFF',
}

HOVER = {
    C['accent']:  '#7080F7',
    C['accent2']: '#52E8BC',
    C['warn']:    '#F6BC4A',
    C['danger']:  '#F47070',
    C['card']:    '#272D42',
}

# =========================================================
# REUSABLE WIDGETS
# =========================================================

def make_card(parent):
    """Card with border"""
    return tk.Frame(
        parent, bg=C['card'],
        highlightbackground=C['border'], highlightthickness=1
    )

def make_button(parent, text, cmd, color=None):
    """Styled button with hover effect"""
    bg = color or C['accent']
    hover_bg = HOVER.get(bg, bg)
    
    btn = tk.Button(
        parent, text=text, command=cmd,
        bg=bg, fg=C['white'], relief='flat', bd=0,
        padx=14, pady=8, font=('Segoe UI Semibold', 10),
        cursor='hand2', activebackground=hover_bg, activeforeground=C['white']
    )
    btn.bind('<Enter>', lambda _: btn.config(bg=hover_bg))
    btn.bind('<Leave>', lambda _: btn.config(bg=bg))
    return btn

def make_label(parent, text, font=None, fg=None, bg=None):
    """Styled label"""
    return tk.Label(
        parent, text=text,
        font=font or ('Segoe UI', 10),
        fg=fg or C['text'], bg=bg or C['bg']
    )

def make_entry(parent, placeholder=''):
    """Styled entry with placeholder"""
    e = tk.Entry(
        parent, bg=C['bg'], fg=C['text'], insertbackground=C['text'],
        relief='flat', bd=0, font=('Segoe UI', 10),
        highlightthickness=1, highlightbackground=C['border'],
        highlightcolor=C['accent']
    )
    if placeholder:
        e.insert(0, placeholder)
        e.config(fg=C['subtext'])
        def on_focus_in(_):
            if e.get() == placeholder:
                e.delete(0, tk.END)
                e.config(fg=C['text'])
        def on_focus_out(_):
            if not e.get():
                e.insert(0, placeholder)
                e.config(fg=C['subtext'])
        e.bind('<FocusIn>', on_focus_in)
        e.bind('<FocusOut>', on_focus_out)
    return e

def labeled_entry(parent, bg, label_text, placeholder=''):
    """Label + Entry combo"""
    make_label(parent, label_text, font=('Segoe UI Semibold', 9),
               fg=C['subtext'], bg=bg).pack(anchor='w', pady=(8, 3))
    e = make_entry(parent, placeholder)
    e.pack(fill='x', ipady=6)
    return e

def placeholder_value(entry_widget, placeholder):
    """Get value, return '' if placeholder"""
    val = entry_widget.get().strip()
    return '' if val == placeholder else val

def popup(root, title, w, h):
    """Modal popup window"""
    win = tk.Toplevel(root)
    win.title(title)
    win.geometry(f'{w}x{h}')
    win.configure(bg=C['surface'])
    win.resizable(False, False)
    win.grab_set()
    body = tk.Frame(win, bg=C['surface'])
    body.pack(fill='both', expand=True, padx=24, pady=24)
    make_label(body, title, font=('Segoe UI Black', 20),
               fg=C['text'], bg=C['surface']).pack(anchor='w', pady=(0, 18))
    return win, body

# =========================================================
# MAIN APPLICATION
# =========================================================

class VISMA:

    def __init__(self, root):
        self.root = root
        self.root.title('VISMA — Visitor Information & Smart Monitoring')
        self.root.geometry('1450x850')
        self.root.configure(bg=C['bg'])
        self.current_event = None
        self.current_user = None
        self._toast_job = None
        self._connect_db()
        self._setup_styles()
        self.show_login()

    # =====================================================
    # DATABASE CONNECTION
    # =====================================================

    def _connect_db(self):
        try:
            self.db = mysql.connector.connect(
                host='localhost',
                user='root',
                password='',
                database='visitor_system_db',
            )
            self.cursor = self.db.cursor(dictionary=True)
        except Exception as e:
            messagebox.showerror('Database Error', str(e))
            self.root.destroy()

    def _query(self, sql, params=()):
        self.cursor.execute(sql, params)
        return self.cursor.fetchall()

    def _execute(self, sql, params=()):
        self.cursor.execute(sql, params)
        self.db.commit()

    # =====================================================
    # TREEVIEW STYLE
    # =====================================================

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Treeview',
            background=C['surface'], foreground=C['text'],
            fieldbackground=C['surface'], rowheight=32,
            borderwidth=0, font=('Segoe UI', 10))
        style.configure('Treeview.Heading',
            background=C['card'], foreground=C['subtext'],
            borderwidth=0, font=('Segoe UI Semibold', 9))
        style.map('Treeview',
            background=[('selected', C['accent'])],
            foreground=[('selected', C['white'])])

    # =====================================================
    # TOAST NOTIFICATION
    # =====================================================

    def toast(self, message, color=None):
        if self._toast_job:
            self.root.after_cancel(self._toast_job)
        bar = self._toast_bar
        bar.config(text=f'  {message}', bg=color or C['accent2'])
        bar.pack(side='bottom', fill='x')
        bar.lift()
        self._toast_job = self.root.after(3000, self._hide_toast)

    def _hide_toast(self):
        self._toast_bar.pack_forget()
        self._toast_job = None

    # =====================================================
    # LOGIN SCREEN
    # =====================================================

    def show_login(self):
        # Clear everything
        for w in self.root.winfo_children():
            w.destroy()

        # Center container
        container = tk.Frame(self.root, bg=C['bg'])
        container.place(relx=0.5, rely=0.5, anchor='center')

        # Logo
        make_label(container, 'VISMA',
                   font=('Segoe UI Black', 36),
                   fg=C['white'], bg=C['bg']).pack(pady=(0, 4))

        make_label(container, 'Visitor Information & Smart Monitoring',
                   font=('Segoe UI', 10),
                   fg=C['subtext'], bg=C['bg']).pack(pady=(0, 30))

        # Login card
        card = make_card(container)
        card.pack()

        inner = tk.Frame(card, bg=C['card'])
        inner.pack(padx=40, pady=36)

        make_label(inner, 'Sign In',
                   font=('Segoe UI Black', 18),
                   fg=C['text'], bg=C['card']).pack(anchor='w', pady=(0, 20))

        # Username
        make_label(inner, 'Username',
                   font=('Segoe UI Semibold', 9),
                   fg=C['subtext'], bg=C['card']).pack(anchor='w', pady=(4, 3))

        username_e = tk.Entry(
            inner, bg=C['bg'], fg=C['text'], insertbackground=C['text'],
            relief='flat', bd=0, font=('Segoe UI', 12),
            highlightthickness=1, highlightbackground=C['border'],
            highlightcolor=C['accent']
        )
        username_e.pack(fill='x', ipady=8, pady=(0, 8))
        username_e.insert(0, 'admin')

        # Password
        make_label(inner, 'Password',
                   font=('Segoe UI Semibold', 9),
                   fg=C['subtext'], bg=C['card']).pack(anchor='w', pady=(4, 3))

        pass_e = tk.Entry(
            inner, bg=C['bg'], fg=C['text'], insertbackground=C['text'],
            relief='flat', bd=0, font=('Segoe UI', 12),
            highlightthickness=1, highlightbackground=C['border'],
            highlightcolor=C['accent'], show='*'
        )
        pass_e.pack(fill='x', ipady=8, pady=(0, 8))
        pass_e.insert(0, 'admin123')

        # Error label
        error_label = make_label(inner, '', fg=C['danger'], bg=C['card'])
        error_label.pack(anchor='w', pady=(4, 0))

        def do_login():
            username = username_e.get().strip()
            password = pass_e.get().strip()

            if not username or not password:
                error_label.config(text='Please enter username and password.')
                return

            rows = self._query(
                'SELECT * FROM staff WHERE username=%s AND password_hash=%s',
                (username, password)
            )

            if rows:
                self.current_user = rows[0]
                container.destroy()
                self._build_main_interface()
                self._reload_events()
                self.show_home()
                self.toast(f'Welcome, {self.current_user["full_name"]}! 👋')
            else:
                error_label.config(text='Invalid username or password.')

        make_button(inner, '🔐  Sign In', do_login).pack(anchor='w', pady=(16, 0))
        pass_e.bind('<Return>', lambda _: do_login())
        username_e.bind('<Return>', lambda _: pass_e.focus())

    # =====================================================
    # BUILD MAIN INTERFACE
    # =====================================================

    def _build_main_interface(self):
        # Sidebar
        self.sidebar = tk.Frame(self.root, bg=C['surface'], width=230)
        self.sidebar.pack(side='left', fill='y')
        self.sidebar.pack_propagate(False)

        # Logo
        make_label(self.sidebar, 'VISMA',
                   font=('Segoe UI Black', 22),
                   fg=C['white'], bg=C['surface']).pack(anchor='w', padx=20, pady=(20, 0))

        make_label(self.sidebar, 'Event Management',
                   font=('Segoe UI', 9),
                   fg=C['subtext'], bg=C['surface']).pack(anchor='w', padx=20)

        # Divider
        tk.Frame(self.sidebar, bg=C['border'], height=1).pack(fill='x', padx=18, pady=16)

        # Event selector
        sel = tk.Frame(self.sidebar, bg=C['surface'])
        sel.pack(fill='x', padx=18)

        make_label(sel, 'SELECT EVENT',
                   font=('Segoe UI Semibold', 8),
                   fg=C['accent'], bg=C['surface']).pack(anchor='w', pady=(0, 6))

        self.event_combo = ttk.Combobox(sel, state='readonly')
        self.event_combo.pack(fill='x')
        self.event_combo.bind('<<ComboboxSelected>>', self._on_combo_select)

        # Divider
        tk.Frame(self.sidebar, bg=C['border'], height=1).pack(fill='x', padx=18, pady=16)

        # Nav buttons
        nav = tk.Frame(self.sidebar, bg=C['surface'])
        nav.pack(fill='x', padx=18)

        make_button(nav, '🏠  Home',       self.show_home,   C['card']).pack(fill='x', pady=3)
        make_button(nav, '📋  All Events', self.show_events, C['card']).pack(fill='x', pady=3)

        # Divider
        tk.Frame(self.sidebar, bg=C['border'], height=1).pack(fill='x', padx=18, pady=16)

        # Logout
        make_button(nav, '🚪  Logout', self.logout, C['danger']).pack(fill='x', pady=3)

        # Main content area
        right = tk.Frame(self.root, bg=C['bg'])
        right.pack(side='left', fill='both', expand=True)

        self.main = tk.Frame(right, bg=C['bg'])
        self.main.pack(fill='both', expand=True)

        # Toast bar
        self._toast_bar = tk.Label(
            right, text='', font=('Segoe UI Semibold', 10),
            bg=C['surface'], fg=C['white'], anchor='w', padx=18, pady=10
        )

    # =====================================================
    # LOGOUT
    # =====================================================

    def logout(self):
        self.current_user = None
        self.current_event = None
        for w in self.root.winfo_children():
            w.destroy()
        self.show_login()

    # =====================================================
    # HELPERS
    # =====================================================

    def _clear_main(self):
        for w in self.main.winfo_children():
            w.destroy()

    def _reload_events(self):
        self.events = self._query('SELECT * FROM events ORDER BY event_id DESC')
        self.event_combo['values'] = [e['event_name'] for e in self.events]

    def _on_combo_select(self, _=None):
        name = self.event_combo.get()
        rows = self._query('SELECT * FROM events WHERE event_name=%s', (name,))
        if rows:
            self.current_event = rows[0]
            self.show_dashboard()

    def _select_event(self, event):
        self.current_event = event
        self.event_combo.set(event['event_name'])
        self.show_dashboard()

    # =====================================================
    # STAT CARD
    # =====================================================

    def _stat_card(self, parent, label, value, color):
        c = make_card(parent)
        c.pack(side='left', fill='x', expand=True, padx=6)
        tk.Frame(c, bg=color, height=3).pack(fill='x')
        make_label(c, str(value),
                   font=('Segoe UI Black', 26),
                   fg=color, bg=C['card']).pack(pady=(14, 0))
        make_label(c, label,
                   font=('Segoe UI Semibold', 9),
                   fg=C['subtext'], bg=C['card']).pack(pady=(4, 14))

    # =====================================================
    # HOME SCREEN
    # =====================================================

    def show_home(self):
        self._clear_main()

        # Hero card
        hero = make_card(self.main)
        hero.pack(fill='x', padx=24, pady=24)

        wrap = tk.Frame(hero, bg=C['card'])
        wrap.pack(fill='x', padx=28, pady=28)

        make_label(wrap, 'Welcome to VISMA 👋',
                   font=('Segoe UI Black', 26),
                   fg=C['text'], bg=C['card']).pack(anchor='w')

        make_label(wrap, 'Select an event from the sidebar, or create a new one below.',
                   font=('Segoe UI', 11),
                   fg=C['subtext'], bg=C['card']).pack(anchor='w', pady=(6, 0))

        make_button(wrap, '＋  Create Event', self.open_create_event, C['accent']).pack(anchor='w', pady=(18, 0), ipadx=20, ipady=6)

        # Recent events
        if self.events:
            make_label(self.main, 'Recent Events',
                       font=('Segoe UI Semibold', 12),
                       fg=C['subtext'], bg=C['bg']).pack(anchor='w', padx=24, pady=(12, 6))

            for event in self.events[:3]:
                c = make_card(self.main)
                c.pack(fill='x', padx=24, pady=4)

                row = tk.Frame(c, bg=C['card'])
                row.pack(fill='x', padx=16, pady=12)

                left = tk.Frame(row, bg=C['card'])
                left.pack(side='left')

                make_label(left, event['event_name'],
                           font=('Segoe UI Semibold', 12),
                           fg=C['text'], bg=C['card']).pack(anchor='w')

                meta = []
                if event.get('event_date'):
                    meta.append(str(event['event_date']))
                if event.get('location'):
                    meta.append(event['location'])
                if meta:
                    make_label(left, ' • '.join(meta),
                               font=('Segoe UI', 9),
                               fg=C['subtext'], bg=C['card']).pack(anchor='w')

                type_label = 'Simple' if event['event_type'] == 'simple' else 'Classified'
                type_color = C['accent2'] if event['event_type'] == 'simple' else C['accent']
                make_label(left, type_label,
                           font=('Segoe UI', 8),
                           fg=type_color, bg=C['card']).pack(anchor='w')

                make_button(row, 'Open',
                            lambda e=event: self._select_event(e)).pack(side='right')

    # =====================================================
    # ALL EVENTS
    # =====================================================

    def show_events(self):
        self._clear_main()

        # Header
        top = tk.Frame(self.main, bg=C['bg'])
        top.pack(fill='x', padx=24, pady=(24, 14))

        make_label(top, 'All Events',
                   font=('Segoe UI Black', 22),
                   fg=C['text'], bg=C['bg']).pack(side='left')

        make_button(top, '＋  Create Event',
                    self.open_create_event).pack(side='right')

        if not self.events:
            make_label(self.main, 'No events yet. Create one!',
                       font=('Segoe UI', 11),
                       fg=C['subtext'], bg=C['bg']).pack(padx=24, pady=20)
            return

        for event in self.events:
            c = make_card(self.main)
            c.pack(fill='x', padx=24, pady=5)

            row = tk.Frame(c, bg=C['card'])
            row.pack(fill='x', padx=20, pady=14)

            left = tk.Frame(row, bg=C['card'])
            left.pack(side='left', fill='x', expand=True)

            make_label(left, event['event_name'],
                       font=('Segoe UI Semibold', 14),
                       fg=C['text'], bg=C['card']).pack(anchor='w')

            meta = []
            if event.get('event_date'):
                meta.append(str(event['event_date']))
            if event.get('location'):
                meta.append(event['location'])

            # Event type badge
            if event['event_type'] == 'simple':
                meta.append('🔵 Simple')
            else:
                meta.append('🟣 Classified')

            if meta:
                make_label(left, ' • '.join(meta),
                           font=('Segoe UI', 9),
                           fg=C['subtext'], bg=C['card']).pack(anchor='w', pady=(3, 0))

            btns = tk.Frame(row, bg=C['card'])
            btns.pack(side='right')

            make_button(btns, 'Open',
                        lambda e=event: self._select_event(e)).pack(side='left', padx=(0, 6))

            make_button(btns, '🗑  Delete',
                        lambda e=event: self._delete_event(e),
                        C['danger']).pack(side='left')

    # =====================================================
    # DELETE EVENT
    # =====================================================

    def _delete_event(self, event):
        confirmed = messagebox.askyesno(
            'Delete Event',
            f'Delete "{event["event_name"]}" and ALL its visitors?\n\nThis cannot be undone.'
        )
        if not confirmed:
            return

        self._execute('DELETE FROM visitors WHERE event_id=%s', (event['event_id'],))
        self._execute('DELETE FROM events WHERE event_id=%s', (event['event_id'],))

        if self.current_event and self.current_event['event_id'] == event['event_id']:
            self.current_event = None
            self.event_combo.set('')

        self._reload_events()
        self.show_events()
        self.toast(f'"{event["event_name"]}" deleted.', C['danger'])

            # =====================================================
    # CREATE EVENT
    # =====================================================

    def open_create_event(self):
        win, body = popup(self.root, 'Create Event', 440, 420)

        name_e     = labeled_entry(body, C['surface'], 'Event Name *', 'e.g. Tech Summit 2025')
        date_e     = labeled_entry(body, C['surface'], 'Date',         'YYYY-MM-DD')
        location_e = labeled_entry(body, C['surface'], 'Location',     'e.g. SMX Convention Center')

        # Event type selection
        make_label(body, 'Visitor Classification',
                   font=('Segoe UI Semibold', 9),
                   fg=C['subtext'], bg=C['surface']).pack(anchor='w', pady=(12, 3))

        type_var = tk.StringVar(value='simple')
        type_frame = tk.Frame(body, bg=C['surface'])
        type_frame.pack(fill='x')

        tk.Radiobutton(type_frame, text='Simple (no visitor types)', variable=type_var,
                       value='simple', bg=C['surface'], fg=C['text'],
                       selectcolor=C['bg'], activebackground=C['surface'],
                       activeforeground=C['text'], font=('Segoe UI', 10)).pack(anchor='w')

        tk.Radiobutton(type_frame, text='Classified (VIP, Speaker, Sponsor)', variable=type_var,
                       value='classified', bg=C['surface'], fg=C['text'],
                       selectcolor=C['bg'], activebackground=C['surface'],
                       activeforeground=C['text'], font=('Segoe UI', 10)).pack(anchor='w')

        # Classified options (hidden by default)
        classified_frame = tk.Frame(body, bg=C['surface'])

        make_label(classified_frame, 'Enable Visitor Types:',
                   font=('Segoe UI Semibold', 8),
                   fg=C['subtext'], bg=C['surface']).pack(anchor='w', pady=(8, 4))

        vip_var     = tk.BooleanVar(value=True)
        speaker_var = tk.BooleanVar(value=True)
        sponsor_var = tk.BooleanVar(value=False)

        tk.Checkbutton(classified_frame, text='VIP', variable=vip_var,
                       bg=C['surface'], fg=C['text'], selectcolor=C['bg'],
                       activebackground=C['surface'], activeforeground=C['text'],
                       font=('Segoe UI', 10)).pack(anchor='w')
        tk.Checkbutton(classified_frame, text='Speaker', variable=speaker_var,
                       bg=C['surface'], fg=C['text'], selectcolor=C['bg'],
                       activebackground=C['surface'], activeforeground=C['text'],
                       font=('Segoe UI', 10)).pack(anchor='w')
        tk.Checkbutton(classified_frame, text='Sponsor', variable=sponsor_var,
                       bg=C['surface'], fg=C['text'], selectcolor=C['bg'],
                       activebackground=C['surface'], activeforeground=C['text'],
                       font=('Segoe UI', 10)).pack(anchor='w')

        def show_classified(*_):
            if type_var.get() == 'classified':
                classified_frame.pack(fill='x', pady=(4, 0))
            else:
                classified_frame.pack_forget()

        type_var.trace('w', show_classified)

        def save():
            name = placeholder_value(name_e, 'e.g. Tech Summit 2025')
            if not name:
                messagebox.showerror('Error', 'Event name is required.', parent=win)
                return

            etype = type_var.get()

            self._execute(
                'INSERT INTO events (event_name, event_date, location, event_type) VALUES (%s,%s,%s,%s)',
                (name,
                 placeholder_value(date_e, 'YYYY-MM-DD') or None,
                 placeholder_value(location_e, 'e.g. SMX Convention Center') or None,
                 etype)
            )
            event_id = self.cursor.lastrowid

            if etype == 'simple':
                self._execute('INSERT INTO simple_events (event_id) VALUES (%s)', (event_id,))
            else:
                self._execute(
                    'INSERT INTO classified_events (event_id, has_vip, has_speaker, has_sponsor) VALUES (%s,%s,%s,%s)',
                    (event_id, vip_var.get(), speaker_var.get(), sponsor_var.get())
                )

            win.destroy()
            self._reload_events()
            self.show_events()
            self.toast(f'Event "{name}" created ✅')

        make_button(body, '✅  Create Event', save).pack(anchor='w', pady=(20, 0))

    # =====================================================
    # DASHBOARD
    # =====================================================

    def show_dashboard(self):
        if not self.current_event:
            return

        self._clear_main()
        event = self.current_event

        # Header
        top = tk.Frame(self.main, bg=C['bg'])
        top.pack(fill='x', padx=24, pady=(24, 10))

        left = tk.Frame(top, bg=C['bg'])
        left.pack(side='left')

        make_label(left, event['event_name'],
                   font=('Segoe UI Black', 24),
                   fg=C['text'], bg=C['bg']).pack(anchor='w')

        meta = []
        if event.get('event_date'):
            meta.append(str(event['event_date']))
        if event.get('location'):
            meta.append(event['location'])
        type_badge = '🔵 Simple' if event['event_type'] == 'simple' else '🟣 Classified'
        meta.append(type_badge)
        if meta:
            make_label(left, ' • '.join(meta),
                       font=('Segoe UI', 10),
                       fg=C['subtext'], bg=C['bg']).pack(anchor='w')

        # Action buttons
        actions = tk.Frame(top, bg=C['bg'])
        actions.pack(side='right')

        make_button(actions, '➕  Register Visitor',
                    self.open_register).pack(side='left', padx=4)
        make_button(actions, '✅  Check In / Out',
                    self.open_checkin, C['accent2']).pack(side='left', padx=4)
        make_button(actions, '📤  Export CSV',
                    self._export_csv, C['warn']).pack(side='left', padx=4)

        # Stats
        rows = self._query(
            '''SELECT COUNT(*) total,
                      SUM(status="checked_in")  inside_now,
                      SUM(status="checked_out") left_out
               FROM visitors WHERE event_id=%s''',
            (event['event_id'],)
        )
        s = rows[0] if rows else {'total': 0, 'inside_now': 0, 'left_out': 0}

        stats = tk.Frame(self.main, bg=C['bg'])
        stats.pack(fill='x', padx=24, pady=(6, 14))

        self._stat_card(stats, 'Registered',  s['total']      or 0, C['accent'])
        self._stat_card(stats, 'Inside',       s['inside_now'] or 0, C['accent2'])
        self._stat_card(stats, 'Checked Out',  s['left_out']   or 0, C['warn'])

        # Visitor table
        table_card = make_card(self.main)
        table_card.pack(fill='both', expand=True, padx=24, pady=(0, 24))

        table_top = tk.Frame(table_card, bg=C['card'])
        table_top.pack(fill='x', padx=18, pady=14)

        make_label(table_top, 'Visitors',
                   font=('Segoe UI Semibold', 14),
                   fg=C['text'], bg=C['card']).pack(side='left')

        self.search_entry = make_entry(table_top, placeholder='Search by name or code…')
        self.search_entry.pack(side='right', ipady=5, ipadx=4)
        self.search_entry.bind('<KeyRelease>', lambda _: self._load_visitors())

        # Determine columns based on event type
        if event['event_type'] == 'classified':
            cols = ('Code', 'Name', 'Type', 'Email', 'Phone', 'Status')
            col_widths = {'Code': 120, 'Name': 150, 'Type': 80, 'Email': 170, 'Phone': 120, 'Status': 100}
        else:
            cols = ('Code', 'Name', 'Email', 'Phone', 'Status')
            col_widths = {'Code': 140, 'Name': 180, 'Email': 200, 'Phone': 130, 'Status': 110}

        self.tree = ttk.Treeview(table_card, columns=cols, show='headings', selectmode='browse')

        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor='center', width=col_widths.get(col, 120))

        self.tree.pack(fill='both', expand=True, padx=12)

        bar = tk.Frame(table_card, bg=C['card'])
        bar.pack(fill='x', padx=12, pady=8)

        make_button(bar, '🗑  Delete Selected Visitor',
                    self._delete_visitor, C['danger']).pack(side='right')

        self._load_visitors()

    # =====================================================
    # LOAD VISITORS
    # =====================================================

    def _load_visitors(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        term = self.search_entry.get().strip()
        if term == 'Search by name or code…':
            term = ''

        if term:
            rows = self._query(
                '''SELECT * FROM visitors
                   WHERE event_id=%s AND (name LIKE %s OR visitor_code LIKE %s)
                   ORDER BY visitor_id DESC''',
                (self.current_event['event_id'], f'%{term}%', f'%{term}%')
            )
        else:
            rows = self._query(
                'SELECT * FROM visitors WHERE event_id=%s ORDER BY visitor_id DESC',
                (self.current_event['event_id'],)
            )

        is_classified = self.current_event['event_type'] == 'classified'

        for v in rows:
            if is_classified:
                self.tree.insert('', 'end', iid=str(v['visitor_id']), values=(
                    v['visitor_code'],
                    v['name'],
                    v.get('visitor_type', 'regular').title(),
                    v['email'] or '',
                    v['phone'] or '',
                    v['status'],
                ))
            else:
                self.tree.insert('', 'end', iid=str(v['visitor_id']), values=(
                    v['visitor_code'],
                    v['name'],
                    v['email'] or '',
                    v['phone'] or '',
                    v['status'],
                ))

    # =====================================================
    # DELETE VISITOR
    # =====================================================

    def _delete_visitor(self):
        selected = self.tree.selection()
        if not selected:
            self.toast('Select a visitor row first.', C['warn'])
            return

        visitor_id = int(selected[0])
        name = self.tree.item(selected[0])['values'][1]

        confirmed = messagebox.askyesno(
            'Delete Visitor',
            f'Delete "{name}"? This cannot be undone.'
        )
        if not confirmed:
            return

        self._execute('DELETE FROM visitors WHERE visitor_id=%s', (visitor_id,))
        self.show_dashboard()
        self.toast(f'Visitor "{name}" removed.')

            # =====================================================
    # REGISTER VISITOR
    # =====================================================

    def open_register(self):
        event = self.current_event
        is_classified = event['event_type'] == 'classified'

        # Get classified options if applicable
        classified_info = None
        if is_classified:
            classified_info = self._query(
                'SELECT * FROM classified_events WHERE event_id=%s',
                (event['event_id'],)
            )
            if classified_info:
                classified_info = classified_info[0]

        win, body = popup(self.root, 'Register Visitor', 430, 340 if not is_classified else 420)

        name_e  = labeled_entry(body, C['surface'], 'Full Name *',  'e.g. Juan dela Cruz')
        email_e = labeled_entry(body, C['surface'], 'Email',        'e.g. juan@email.com')
        phone_e = labeled_entry(body, C['surface'], 'Phone',        'e.g. 09XXXXXXXXX')

        type_var = tk.StringVar(value='regular')

        if is_classified and classified_info:
            make_label(body, 'Visitor Type',
                       font=('Segoe UI Semibold', 9),
                       fg=C['subtext'], bg=C['surface']).pack(anchor='w', pady=(12, 3))

            type_frame = tk.Frame(body, bg=C['surface'])
            type_frame.pack(fill='x')

            tk.Radiobutton(type_frame, text='Regular', variable=type_var,
                           value='regular', bg=C['surface'], fg=C['text'],
                           selectcolor=C['bg'], activebackground=C['surface'],
                           activeforeground=C['text'], font=('Segoe UI', 10)
                           ).pack(side='left', padx=(0, 12))

            if classified_info.get('has_vip'):
                tk.Radiobutton(type_frame, text='VIP', variable=type_var,
                               value='vip', bg=C['surface'], fg=C['text'],
                               selectcolor=C['bg'], activebackground=C['surface'],
                               activeforeground=C['text'], font=('Segoe UI', 10)
                               ).pack(side='left', padx=(0, 12))

            if classified_info.get('has_speaker'):
                tk.Radiobutton(type_frame, text='Speaker', variable=type_var,
                               value='speaker', bg=C['surface'], fg=C['text'],
                               selectcolor=C['bg'], activebackground=C['surface'],
                               activeforeground=C['text'], font=('Segoe UI', 10)
                               ).pack(side='left', padx=(0, 12))

            if classified_info.get('has_sponsor'):
                tk.Radiobutton(type_frame, text='Sponsor', variable=type_var,
                               value='sponsor', bg=C['surface'], fg=C['text'],
                               selectcolor=C['bg'], activebackground=C['surface'],
                               activeforeground=C['text'], font=('Segoe UI', 10)
                               ).pack(side='left')

        def save():
            name = placeholder_value(name_e, 'e.g. Juan dela Cruz')
            if not name:
                messagebox.showerror('Error', 'Full name is required.', parent=win)
                return

            code = f"VIS{datetime.now().strftime('%Y%m%d%H%M%S')}"

            self._execute(
                '''INSERT INTO visitors (visitor_code, name, email, phone, visitor_type, event_id, status)
                   VALUES (%s,%s,%s,%s,%s,%s,'registered')''',
                (code, name,
                 placeholder_value(email_e, 'e.g. juan@email.com'),
                 placeholder_value(phone_e, 'e.g. 09XXXXXXXXX'),
                 type_var.get() if is_classified else 'regular',
                 event['event_id'])
            )

            win.destroy()
            self.show_dashboard()
            self.toast(f'Visitor registered — Code: {code}')

        make_button(body, '💾  Register Visitor', save).pack(anchor='w', pady=(20, 0))

    # =====================================================
    # CHECK IN / OUT
    # =====================================================

    def open_checkin(self):
        win, body = popup(self.root, 'Check In / Out', 430, 300)

        make_label(body, 'Enter visitor code:',
                   font=('Segoe UI Semibold', 9),
                   fg=C['subtext'], bg=C['surface']).pack(anchor='w', pady=(0, 4))

        code_e = make_entry(body)
        code_e.pack(fill='x', ipady=6)
        code_e.focus()

        result_frame = tk.Frame(body, bg=C['surface'])
        result_frame.pack(fill='x', pady=14)

        def find():
            for w in result_frame.winfo_children():
                w.destroy()

            code = code_e.get().strip()
            if not code:
                return

            rows = self._query(
                'SELECT * FROM visitors WHERE visitor_code=%s AND event_id=%s',
                (code, self.current_event['event_id'])
            )

            if not rows:
                messagebox.showerror('Not Found', 'No visitor found with that code.', parent=win)
                return

            v = rows[0]

            make_label(result_frame, v['name'],
                       font=('Segoe UI Black', 16),
                       fg=C['text'], bg=C['surface']).pack(anchor='w')

            status_colors = {
                'registered':  C['subtext'],
                'checked_in':  C['accent2'],
                'checked_out': C['warn'],
            }

            make_label(result_frame,
                       v['status'].replace('_', ' ').title(),
                       font=('Segoe UI', 10),
                       fg=status_colors.get(v['status'], C['subtext']),
                       bg=C['surface']).pack(anchor='w', pady=(3, 12))

            if v['status'] == 'checked_in':
                make_button(result_frame, '⬅  Check Out',
                            lambda: _do('out', v['visitor_code']),
                            C['warn']).pack(anchor='w')
            else:
                make_button(result_frame, '✅  Check In',
                            lambda: _do('in', v['visitor_code']),
                            C['accent2']).pack(anchor='w')

        def _do(direction, code):
            if direction == 'in':
                self._execute(
                    'UPDATE visitors SET status="checked_in", check_in_time=%s WHERE visitor_code=%s',
                    (datetime.now(), code)
                )
                msg = 'Visitor checked in ✅'
                color = C['accent2']
            else:
                self._execute(
                    'UPDATE visitors SET status="checked_out", check_out_time=%s WHERE visitor_code=%s',
                    (datetime.now(), code)
                )
                msg = 'Visitor checked out ⬅'
                color = C['warn']

            win.destroy()
            self.show_dashboard()
            self.toast(msg, color)

        code_e.bind('<Return>', lambda _: find())
        make_button(body, '🔍  Find Visitor', find).pack(anchor='w')

    # =====================================================
    # EXPORT CSV
    # =====================================================

    def _export_csv(self):
        fn = filedialog.asksaveasfilename(
            defaultextension='.csv',
            filetypes=[('CSV files', '*.csv')],
            initialfile=f"{self.current_event['event_name'].replace(' ', '_')}_visitors",
        )
        if not fn:
            return

        rows = self._query(
            'SELECT * FROM visitors WHERE event_id=%s',
            (self.current_event['event_id'],)
        )

        if not rows:
            self.toast('No visitors to export.', C['warn'])
            return

        with open(fn, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)

        self.toast(f'CSV exported — {len(rows)} visitors saved.')

# =========================================================
# RUN
# =========================================================

if __name__ == '__main__':
    root = tk.Tk()
    app = VISMA(root)
    root.mainloop()