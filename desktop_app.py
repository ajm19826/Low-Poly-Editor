import tkinter as tk
from tkinter import ttk, messagebox
import threading

from backend.projects.repository import create_project, get_project, list_projects, update_project
from backend.ai.limited_director import generate_limited_plan
from backend.ai.production_director import generate_local_plan
from backend.characters.service import initialize_characters_table, list_characters
from backend.voices.service import VOICE_CATALOG, assign_auto
from backend.voices.tts import synthesize
from backend.audio.music import generate_music, generate_sfx
from backend.voicepacks.voicepack import export_voicepack
from backend.rendering.worker import render_project


class LowPolyDesktopApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Low Poly AI Video Studio')
        self.geometry('1180x760')
        self.minsize(940, 620)
        self.configure(bg='#0b1114')
        self.selected_project_id = None

        style = ttk.Style(self)
        try:
            style.theme_use('clam')
        except Exception:
            pass
        style.configure('.', background='#0b1114', foreground='#eef5f7', fieldbackground='#11191b', font=('Segoe UI', 10))
        style.configure('TButton', background='#1c3033', foreground='#dff7f4', padding=(12, 8), borderwidth=0)
        style.map('TButton', background=[('active', '#2a4a4d'), ('pressed', '#6cc5bf')], foreground=[('active', '#ffffff')])
        style.configure('Horizontal.TProgressbar', background='#74d1c9', troughcolor='#1a2427', thickness=8)
        style.configure('TNotebook', background='#0b1114', borderwidth=0)
        style.configure('TNotebook.Tab', background='#172024', foreground='#9acbc8', padding=(12, 8))
        style.map('TNotebook.Tab', background=[('selected', '#203235')], foreground=[('selected', '#dffafa')])
        style.configure('TFrame', background='#0b1114')
        style.configure('TLabel', background='#0b1114', foreground='#eef5f7')
        style.configure('Title.TLabel', font=('Segoe UI', 20, 'bold'))

        header = ttk.Frame(self)
        header.pack(fill='x', padx=16, pady=(12, 8))
        ttk.Label(header, text='LOW POLY', style='Title.TLabel').pack(side='left')
        ttk.Label(header, text='AI VIDEO STUDIO', foreground='#78aead').pack(side='left', padx=(8, 0), pady=(8, 0))
        ttk.Button(header, text='Local runtime', command=lambda: messagebox.showinfo('Local runtime', 'Uses local SQLite, Piper, Ollama if installed, and FFmpeg.')).pack(side='right')

        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill='both', expand=True, padx=12, pady=(0, 12))

        self.projects_page = ttk.Frame(self.tabs)
        self.new_page = ttk.Frame(self.tabs)
        self.characters_page = ttk.Frame(self.tabs)
        self.voices_page = ttk.Frame(self.tabs)
        self.scenes_page = ttk.Frame(self.tabs)
        self.preview_page = ttk.Frame(self.tabs)
        self.render_page = ttk.Frame(self.tabs)
        self.tutorial_page = ttk.Frame(self.tabs)

        for page, name in (
            (self.projects_page, 'Projects'),
            (self.new_page, 'New Video'),
            (self.characters_page, 'Characters'),
            (self.voices_page, 'Voice Library'),
            (self.scenes_page, 'Scene Editor'),
            (self.preview_page, 'Preview'),
            (self.render_page, 'Render Queue'),
            (self.tutorial_page, 'Tutorial'),
        ):
            self.tabs.add(page, text=name)

        self.build_projects()
        self.build_new_video()
        self.build_characters()
        self.build_voices()
        self.build_scenes()
        self.build_preview()
        self.build_render()
        self.build_tutorial()
        self.refresh_projects()

    def panel(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill='both', expand=True, padx=12, pady=12)
        return frame

    def build_projects(self):
        panel = self.panel(self.projects_page)
        toolbar = ttk.Frame(panel)
        toolbar.pack(fill='x')
        ttk.Label(toolbar, text='Projects', style='Title.TLabel').pack(side='left')
        ttk.Button(toolbar, text='Refresh', command=self.refresh_projects).pack(side='right')

        self.project_tree = ttk.Treeview(panel, columns=('title', 'status', 'updated'), show='headings')
        self.project_tree.heading('title', text='Title')
        self.project_tree.heading('status', text='Status')
        self.project_tree.heading('updated', text='Updated')
        self.project_tree.column('title', width=560)
        self.project_tree.column('status', width=160)
        self.project_tree.column('updated', width=200)
        self.project_tree.pack(fill='both', expand=True, pady=12)
        self.project_tree.bind('<<TreeviewSelect>>', self.select_project)

    def refresh_projects(self):
        for item in self.project_tree.get_children():
            self.project_tree.delete(item)
        for project in list_projects():
            self.project_tree.insert('', 'end', iid=project['id'], values=(project['title'], project['status'], project['updated_at'][:19]))

    def select_project(self, _event=None):
        selection = self.project_tree.selection()
        if not selection:
            return
        self.selected_project_id = selection[0]
        self.refresh_characters()
        self.refresh_scenes()

    def build_new_video(self):
        panel = self.panel(self.new_page)
        left = ttk.Frame(panel)
        left.pack(side='left', fill='both', expand=True, padx=(0, 12))
        ttk.Label(left, text='Create a video', style='Title.TLabel').pack(anchor='w')
        ttk.Label(left, text='Describe the story', foreground='#9acbc8').pack(anchor='w', pady=(14, 4))
        self.prompt_text = tk.Text(left, height=7, background='#11191b', foreground='#eef5f7', insertbackground='#eef5f7', relief='flat', padx=12, pady=12, font=('Segoe UI', 11))
        self.prompt_text.pack(fill='x')

        options = ttk.Frame(left)
        options.pack(fill='x', pady=(12, 8))
        ttk.Label(options, text='Genre').grid(row=0, column=0, sticky='w')
        ttk.Label(options, text='Length').grid(row=0, column=1, sticky='w', padx=(12, 0))
        ttk.Label(options, text='Format').grid(row=0, column=2, sticky='w', padx=(12, 0))
        self.genre = tk.StringVar(value='Comedy')
        self.duration_option = tk.StringVar(value='30 seconds')
        self.orientation = tk.StringVar(value='Vertical')
        ttk.Combobox(options, textvariable=self.genre, values=['Comedy','Storytelling','Educational','Adventure','Drama','Mystery','Action','Gaming'], state='readonly', width=18).grid(row=1, column=0, sticky='ew')
        ttk.Combobox(options, textvariable=self.duration_option, values=['10 seconds','30 seconds','45 seconds','2 minutes'], state='readonly', width=16).grid(row=1, column=1, sticky='ew', padx=(12, 0))
        ttk.Combobox(options, textvariable=self.orientation, values=['Vertical','Horizontal'], state='readonly', width=16).grid(row=1, column=2, sticky='ew', padx=(12, 0))
        options.columnconfigure(0, weight=1)
        options.columnconfigure(1, weight=1)
        options.columnconfigure(2, weight=1)

        ttk.Button(left, text='Generate story plan', command=self.create_project).pack(pady=(8, 10))

        ttk.Label(left, text='Editable story plan', foreground='#9acbc8').pack(anchor='w')
        self.plan_text = tk.Text(left, height=11, background='#11191b', foreground='#eef5f7', insertbackground='#eef5f7', relief='flat', padx=12, pady=12, font=('Segoe UI', 10), state='disabled')
        self.plan_text.pack(fill='both', expand=True)
        self.accept_button = ttk.Button(left, text='Accept and start creating video', command=self.accept_plan)
        self.accept_button.pack(pady=(10, 0))
        self.accept_button.configure(state='disabled')

        right = ttk.Frame(panel, width=420)
        right.pack(side='right', fill='both')
        self.preview_canvas = tk.Canvas(right, background='#10191b', highlightthickness=1, highlightbackground='#26383b')
        self.preview_canvas.pack(fill='both', expand=True)
        self.preview_canvas.bind('<Configure>', self.draw_preview)

    def draw_preview(self, _event=None):
        canvas = self.preview_canvas
        canvas.delete('all')
        w = canvas.winfo_width()
        h = canvas.winfo_height()
        canvas.create_rectangle(0, 0, w, h, fill='#10191b', outline='')
        canvas.create_polygon(0, h*.72, w, h*.72, w, h, 0, h, fill='#31534d', outline='')
        cx = w//2
        cy = int(h*.62)
        canvas.create_oval(cx-50, cy-220, cx+50, cy-120, fill='#d4a66f', outline='#262b2d')
        canvas.create_rectangle(cx-78, cy-125, cx+78, cy+25, fill='#ff3b30', outline='#262b2d')
        canvas.create_text(cx, cy-50, text='67', fill='white', font=('Segoe UI',36,'bold'))
        canvas.create_rectangle(cx-58, cy+25, cx-14, cy+170, fill='#263e58', outline='#262b2d')
        canvas.create_rectangle(cx+14, cy+25, cx+58, cy+170, fill='#263e58', outline='#262b2d')

    def create_project(self):
        prompt = self.prompt_text.get('1.0', 'end').strip()
        if not prompt:
            messagebox.showinfo('Story prompt', 'Describe the story you want to create.')
            return
        title = prompt[:64].strip().replace('\n', ' ')
        def work():
            project = create_project(title, f"Genre: {self.genre.get()} • {self.duration_option.get()} • {self.orientation.get()}", prompt)
            local = generate_local_plan(prompt, title)
            if local.get('available') and local.get('plan'):
                plan = local['plan']
                plan['mode'] = 'local_llm'
            else:
                plan = generate_limited_plan(prompt, title)
                plan['mode'] = 'honest_limited_fallback'
                plan['fallback_reason'] = local.get('error', 'No local LLM model is reachable')
            plan['genre'] = self.genre.get()
            plan['duration_option'] = self.duration_option.get()
            plan['orientation'] = self.orientation.get()
            update_project(project['id'], status='story_plan_ready', data=plan)
            initialize_characters_table()
            scenes = plan.get('scenes', [])
            scene_lines = []
            for index, scene in enumerate(scenes, start=1):
                characters = ', '.join(character.get('character_id', 'character') for character in scene.get('characters', []))
                scene_lines.append(f"Scene {index}: {scene.get('environment', 'scene')} • {scene.get('duration', 5)} seconds • {characters}")
            plan_text = f"TITLE\n{title}\n\nGENRE\n{self.genre.get()}\n\nFORMAT\n{self.duration_option.get()} • {self.orientation.get()}\n\nSTORY PLAN\n" + '\n'.join(scene_lines)
            def show_plan():
                self.selected_project_id = project['id']
                self.plan_text.configure(state='normal')
                self.plan_text.delete('1.0', 'end')
                self.plan_text.insert('1.0', plan_text)
                self.accept_button.configure(state='normal')
                self.refresh_projects()
            self.after(0, show_plan)
        threading.Thread(target=work, daemon=True).start()

    def build_characters(self):
        panel = self.panel(self.characters_page)
        ttk.Label(panel, text='Characters', style='Title.TLabel').pack(anchor='w')
        self.character_tree = ttk.Treeview(panel, columns=('name','description','voice'), show='headings')
        self.character_tree.heading('name', text='Name')
        self.character_tree.heading('description', text='Description')
        self.character_tree.heading('voice', text='Voice')
        self.character_tree.pack(fill='both', expand=True, pady=12)

    def refresh_characters(self):
        for item in self.character_tree.get_children():
            self.character_tree.delete(item)
        if not self.selected_project_id:
            return
        for character in list_characters(self.selected_project_id):
            import json
            try:
                voice = json.loads(character['voice']).get('model_id', 'unassigned')
            except Exception:
                voice = 'unassigned'
            self.character_tree.insert('', 'end', values=(character['name'], character['description'], voice))

    def build_voices(self):
        panel = self.panel(self.voices_page)
        ttk.Label(panel, text='Local voice library', style='Title.TLabel').pack(anchor='w')
        self.voice_tree = ttk.Treeview(panel, columns=('name','model','language'), show='headings')
        self.voice_tree.heading('name', text='Voice')
        self.voice_tree.heading('model', text='Model')
        self.voice_tree.heading('language', text='Language')
        self.voice_tree.pack(fill='both', expand=True, pady=12)
        for voice in VOICE_CATALOG:
            self.voice_tree.insert('', 'end', values=(voice['name'], voice['model_id'], voice['language']))
        ttk.Button(panel, text='Generate selected preview', command=self.preview_voice).pack(anchor='w')

    def preview_voice(self):
        selection = self.voice_tree.selection()
        if not selection:
            messagebox.showinfo('Voice preview', 'Select a voice first.')
            return
        voice = VOICE_CATALOG[self.voice_tree.index(selection[0])]
        from pathlib import Path
        output = Path('exports') / f"desktop-{voice['id']}.wav"
        def work():
            try:
                result = synthesize(f"This is {voice['name']}, a local neural voice preview.", output, {'engine':voice['engine'],'model_id':voice['model_id'],'length_scale':voice['length_scale'],'volume':1.0})
                self.after(0, lambda: messagebox.showinfo('Voice preview', f"Generated:\n{result['path']}"))
            except Exception as error:
                self.after(0, lambda: messagebox.showerror('Voice preview failed', str(error)))
        threading.Thread(target=work, daemon=True).start()

    def build_scenes(self):
        panel = self.panel(self.scenes_page)
        ttk.Label(panel, text='Scene timeline', style='Title.TLabel').pack(anchor='w')
        self.scene_tree = ttk.Treeview(panel, columns=('scene','environment','duration','camera'), show='headings')
        self.scene_tree.heading('scene', text='Scene')
        self.scene_tree.heading('environment', text='Environment')
        self.scene_tree.heading('duration', text='Seconds')
        self.scene_tree.heading('camera', text='Camera')
        self.scene_tree.pack(fill='both', expand=True, pady=12)

    def refresh_scenes(self):
        for item in self.scene_tree.get_children():
            self.scene_tree.delete(item)
        if not self.selected_project_id:
            return
        project = get_project(self.selected_project_id)
        for scene in project.get('data', {}).get('scenes', []):
            camera = scene.get('camera', {})
            self.scene_tree.insert('', 'end', values=(scene.get('scene_id',''), scene.get('environment',''), scene.get('duration',0), f"{camera.get('shot','medium')} / {camera.get('movement','static')}"))

    def build_preview(self):
        panel = self.panel(self.preview_page)
        ttk.Label(panel, text='Procedural preview', style='Title.TLabel').pack(anchor='w')
        canvas = tk.Canvas(panel, background='#10191b', highlightthickness=0)
        canvas.pack(fill='both', expand=True, pady=12)
        canvas.bind('<Configure>', lambda event: self.draw_preview_canvas(canvas, event))

    def draw_preview_canvas(self, canvas, event):
        canvas.delete('all')
        w, h = event.width, event.height
        canvas.create_rectangle(0,0,w,h,fill='#10191b',outline='')
        canvas.create_polygon(0,h*.72,w,h*.72,w,h,0,h,fill='#31534d',outline='')
        cx=w//2
        cy=int(h*.64)
        canvas.create_oval(cx-55,cy-240,cx+55,cy-130,fill='#d4a66f',outline='')
        canvas.create_rectangle(cx-90,cy-135,cx+90,cy+25,fill='#ff3b30',outline='')
        canvas.create_text(cx,cy-55,text='67',fill='white',font=('Segoe UI',44,'bold'))

    def build_render(self):
        panel = self.panel(self.render_page)
        ttk.Label(panel, text='Video creation', style='Title.TLabel').pack(anchor='w')

        card = tk.Frame(panel, background='#11191b', highlightthickness=1, highlightbackground='#26383b')
        card.pack(fill='x', pady=(14, 10))
        self.queue_title = tk.Label(card, text='Waiting for an accepted story plan', background='#11191b', foreground='#eef5f7', font=('Segoe UI', 13, 'bold'), anchor='w')
        self.queue_title.pack(fill='x', padx=14, pady=(12, 4))
        self.queue_status = tk.Label(card, text='Queue is empty', background='#11191b', foreground='#91aaa7', anchor='w')
        self.queue_status.pack(fill='x', padx=14)
        self.queue_progress = ttk.Progressbar(card, orient='horizontal', mode='determinate', maximum=100)
        self.queue_progress.pack(fill='x', padx=14, pady=(10, 12))

        self.render_status = tk.Text(panel, height=8, background='#11191b', foreground='#cfe7e4', relief='flat', padx=12, pady=12)
        self.render_status.pack(fill='both', expand=True)

        actions = ttk.Frame(panel)
        actions.pack(fill='x', pady=(10, 0))
        self.play_button = ttk.Button(actions, text='Play Video', command=self.play_video)
        self.play_button.pack(side='left')
        self.download_button = ttk.Button(actions, text='Download Video', command=self.download_video)
        self.download_button.pack(side='left', padx=8)
        self.play_button.configure(state='disabled')
        self.download_button.configure(state='disabled')
        self.completed_output = None

    def start_render(self):
        if not self.selected_project_id:
            messagebox.showinfo('Render', 'Accept a story plan first.')
            return
        project = get_project(self.selected_project_id)
        duration_text = project.get('data', {}).get('duration_option', '30 seconds')
        estimates = {'10 seconds': 'About 1–2 minutes', '30 seconds': 'About 3–5 minutes', '45 seconds': 'About 5–7 minutes', '2 minutes': 'About 12–18 minutes'}
        estimate = estimates.get(duration_text, 'About 3–5 minutes')
        output = __import__('pathlib').Path('exports') / f"desktop-{self.selected_project_id}.mp4"
        self.completed_output = None
        self.play_button.configure(state='disabled')
        self.download_button.configure(state='disabled')
        self.queue_title.configure(text=project['title'])
        self.queue_status.configure(text=f"Creating video • {estimate}")
        self.queue_progress.configure(value=8)
        self.render_status.delete('1.0', 'end')
        self.render_status.insert('1.0', f"Queued: {project['title']}\nEstimated production time: {estimate}\nGenerating local story, voices, scene frames, music, captions, and MP4...\n")
        def work():
            try:
                self.after(0, lambda: (self.queue_progress.configure(value=28), self.queue_status.configure(text='Building characters and scenes')))
                result = render_project(project, output)
                self.completed_output = __import__('pathlib').Path(result['path'])
                self.after(0, lambda: (self.queue_progress.configure(value=100), self.queue_status.configure(text='Complete • Ready to play'), self.render_status.insert('end', f"Complete: {result['path']}\n"), self.play_button.configure(state='normal'), self.download_button.configure(state='normal'), messagebox.showinfo('Video complete', 'Your video is ready. Play it or download it now.')))
            except Exception as error:
                self.after(0, lambda: (self.queue_progress.configure(value=0), self.queue_status.configure(text='Creation failed'), self.render_status.insert('end', f"Failed: {error}\n")))
        threading.Thread(target=work, daemon=True).start()

    def play_video(self):
        if self.completed_output:
            __import__('os').startfile(str(self.completed_output))

    def download_video(self):
        if not self.completed_output:
            return
        from tkinter import filedialog
        destination = filedialog.asksaveasfilename(defaultextension='.mp4', initialfile=self.completed_output.name, filetypes=[('MP4 video','*.mp4')])
        if destination:
            __import__('shutil').copy2(str(self.completed_output), destination)
            messagebox.showinfo('Download complete', destination)

    def build_tutorial(self):
        panel = self.panel(self.tutorial_page)
        ttk.Label(panel, text='How to make a low-poly 3D short', style='Title.TLabel').pack(anchor='w')

        tutorial = tk.Text(panel, background='#11191b', foreground='#dce9e7', insertbackground='#dce9e7', relief='flat', padx=18, pady=18, wrap='word')
        tutorial.pack(fill='both', expand=True, pady=12)
        tutorial.insert('1.0', '''QUICK WORKFLOW

1. Create the story
   Open “New Video.” Enter a clear title and prompt. Describe the setting, characters, joke, conflict, reactions, and ending. Choose a genre. The app creates a local project and asks the local director to produce a scene plan.

2. Review characters
   Open “Characters.” Confirm names, personalities, descriptions, and assigned Piper voice models. Keep character identities consistent across every scene.

3. Cast the voices
   Open “Voice Library.” Preview one of the ten configurations. Select a natural male, warm female, energetic, or calm narrator voice that matches the character. Piper neural models are local; Windows SAPI is only a fallback.

4. Review the scene timeline
   Open “Scene Editor.” Check environments, durations, camera shots, character actions, expressions, dialogue, transitions, and sound-effect cues.

5. Check the preview
   Open “Preview” to inspect the visual direction and recurring character. The preview is a lightweight interface representation; the production renderer uses FFmpeg and 3D frame generation.

6. Render
   Open “Render Queue,” select a project, and start the local render. The renderer produces sequential frames, character and system speech WAV files, procedural music, captions, and a final MP4.

7. Export and review
   Watch the MP4 in a separate player and verify H.264 video, AAC/stereo audio, dialogue timing, captions, and 9:16 or 16:9 framing.

RECOMMENDED SHORT PROMPT

“A red-shirted student named 67 walks into a bright low-poly school hallway. Another student runs up and warns him that a locker is moving. The first student becomes shocked, points, and both characters react quickly with a fast comedic punchline.”

SHOT GUIDANCE

• Use 0.6–2.1 second shots for fast comedy.
• Alternate wide, medium, close-up, and reaction shots.
• Have each speaker move their head, hands, eyebrows, and mouth.
• Use cuts for jokes instead of leaving the camera static.
• Keep dialogue short and natural.
• Place music lower under speech.

CURRENT LOCAL LIMITATIONS

• Ollama is optional. If no local model is installed, the app labels the deterministic fallback honestly.
• Piper neural voice bases are local and offline, but voice previews use the installed models and playback depends on a compatible audio device.
• Windows 7, 6 GB RAM, and integrated graphics need real packaged-runtime and hardware testing.
''')
        tutorial.configure(state='disabled')

        footer = ttk.Frame(panel)
        footer.pack(fill='x')
        ttk.Label(footer, text='Tip: short prompts with setting, characters, conflict, reaction, and punchline produce clearer timelines.', foreground='#85aaa7').pack(side='left')

    def accept_plan(self):
        if not self.selected_project_id:
            return
        edited_plan = self.plan_text.get('1.0', 'end').strip()
        project = get_project(self.selected_project_id)
        data = project.get('data', {})
        data['edited_story_plan'] = edited_plan
        update_project(self.selected_project_id, status='accepted', data=data)
        self.accept_button.configure(state='disabled')
        self.tabs.select(self.render_page)
        self.start_render()


if __name__ == '__main__':
    LowPolyDesktopApp().mainloop()
