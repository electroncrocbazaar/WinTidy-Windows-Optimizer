name='WinTidy'
accent='#84ebc3'
hint='Введи путь к папке для поиска крупных файлов на верхнем уровне'

import tkinter as tk
from tkinter import filedialog, messagebox
import os, threading, queue, subprocess
from pathlib import Path

root = tk.Tk()
root.title(name)
root.geometry("850x550")
root.minsize(760,440)
bg = "#101421"
root.configure(bg=bg)
def label(value,size,color):
    tk.Label(root,text=value,bg=bg,fg=color,font=("Segoe UI",size,"bold")).pack(anchor="w",padx=24)
tk.Frame(root,height=20,bg=bg).pack()
label(name,23,accent)
label(hint,11,"#bcc8df")
field=tk.Entry(root,bg="#202b41",fg="white",insertbackground="white",relief="flat",font=("Segoe UI",13))
field.pack(fill="x",padx=24,pady=12,ipady=8)
bar=tk.Frame(root,bg=bg)
bar.pack(fill="x",padx=24)
out=tk.Text(root,bg="#171e30",fg="#e2e9ff",wrap="word",font=("Consolas",11),relief="flat",padx=16,pady=14,state="disabled")
out.pack(fill="both",expand=True,padx=24,pady=18)
def show(s,clear=True):
    out.config(state="normal")
    if clear: out.delete("1.0","end")
    out.insert("end",str(s)+"\n")
    out.see("end")
    out.config(state="disabled")
def button(title,fn):
    tk.Button(bar,text=title,command=fn,bg=accent,fg="#101421",font=("Segoe UI",10,"bold"),relief="flat",cursor="hand2",padx=12,pady=6).pack(side="left",padx=(0,8))
def change(s):
    if s:
        field.delete(0,"end")
        field.insert(0,s)
def run(fn,done=show):
    for b in bar.winfo_children(): b.config(state="disabled")
    field.config(state="disabled")
    q=queue.Queue()
    def worker():
        try: q.put((True,fn()))
        except Exception as e: q.put((False,str(e)))
    def poll():
        if q.empty(): return root.after(100,poll)
        ok,result=q.get()
        for b in bar.winfo_children(): b.config(state="normal")
        field.config(state="normal")
        if ok: done(result)
        else: show("Ошибка • "+result,False)
    threading.Thread(target=worker,daemon=True).start()
    poll()

import shutil
def scan(path):
    usage=shutil.disk_usage(path)
    rows=[]
    for f in Path(path).iterdir():
        try:
            if not f.is_symlink() and f.is_file(): rows.append((f.stat().st_size,f.name))
        except OSError: continue
    return f"Свободно {usage.free/2**30:.1f} из {usage.total/2**30:.1f} ГиБ\nФайлов • {len(rows)}   |   30 самых крупных\n\n"+"\n".join(f"{size/2**20:10.2f} МиБ   {n}" for size,n in sorted(rows,reverse=True)[:30])
def analyze():
    path=field.get()
    run(lambda:scan(path))
def choose():
    change(filedialog.askdirectory())
    analyze()
change(str(Path.home()))
button("Папка",choose)
button("Анализ",analyze)
button("Память",lambda:os.startfile("ms-settings:storagesense"))
button("Автозагрузка",lambda:os.startfile("ms-settings:startupapps"))
button("Открыть папку",lambda:os.startfile(str(Path(field.get()).resolve())) if Path(field.get()).is_dir() else show("Выбери папку"))
show("Нажми «Анализ». Подпапки пропускаются. Для очистки диска открой «Память».")

root.mainloop()
