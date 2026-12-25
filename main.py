"""XQTL Optimision - cautious Windows diagnostics and reversible tuning."""
from __future__ import annotations
import os, sys, json, shutil, subprocess, tempfile, platform, socket, time, threading
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

APP_NAME = "XQTL OPTIMISION"
ACCENT = "#8b5cf6"
BG = "#0b1020"
PANEL = "#151d32"
TEXT = "#e8ecf8"
MUTED = "#9aa7c2"
CARD = "#151d32"
ASSET_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)) / "assets"


def run_ps(script: str, timeout: int = 20) -> str:
    if os.name != "nt":
        return "This feature is available on Windows 10/11 only."
    p = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
                       capture_output=True, text=True, timeout=timeout, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return (p.stdout or p.stderr).strip()


def is_admin() -> bool:
    if os.name != "nt": return False
    try:
        import ctypes
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception: return False


class UtilityApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("1280x820")
        self.minsize(1020, 700)
        self.mascot_photo = None
        self.mascot_canvas = None
        self._mascot_y = 8
        self._mascot_direction = 1
        self.configure(bg=BG)
        self.style = ttk.Style(self)
        try: self.style.theme_use("clam")
        except tk.TclError: pass
        self.style.configure("Treeview", background=PANEL, foreground=TEXT, fieldbackground=PANEL, rowheight=28)
        self.style.configure("Treeview.Heading", background="#202b45", foreground=TEXT)
        self.style.map("Treeview", background=[("selected", ACCENT)])
        self._build_shell()
        self.show_page("Dashboard")

    def _build_shell(self):
        top = tk.Frame(self, bg="#10172a", height=76, highlightbackground="#26314d", highlightthickness=1)
        top.pack(fill="x"); top.pack_propagate(False)
        brand = tk.Frame(top, bg="#10172a"); brand.pack(side="left", padx=25)
        tk.Label(brand, text="XQTL", fg=TEXT, bg="#10172a", font=("Segoe UI", 22, "bold")).pack(side="left", pady=15)
        tk.Label(brand, text=" OPTIMISION", fg=ACCENT, bg="#10172a", font=("Segoe UI", 12, "bold")).pack(side="left", pady=21)
        tk.Label(top, text="PC PERFORMANCE  /  SAFE TUNING", fg=MUTED, bg="#10172a", font=("Segoe UI", 9, "bold")).pack(side="left", padx=24)
        self.admin_label = tk.Label(top, text=("● ADMIN" if is_admin() else "● STANDARD USER"), fg="#c4b5fd", bg="#252044", font=("Segoe UI", 9, "bold"), padx=14, pady=8)
        self.admin_label.pack(side="right", padx=22, pady=16)
        body = tk.Frame(self, bg=BG); body.pack(fill="both", expand=True)
        side = tk.Frame(body, bg="#10172a", width=224); side.pack(side="left", fill="y"); side.pack_propagate(False)
        self.content = tk.Frame(body, bg=BG); self.content.pack(side="left", fill="both", expand=True, padx=30, pady=26)
        tk.Label(side, text="YOUR WORKSPACE", bg="#10172a", fg="#7f8eae", font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=20, pady=(25, 12))
        for name in ["Dashboard", "Optimizer", "System Info", "Diagnostics", "Game Mode", "Cleanup", "Startup Apps", "Network Tools", "Restore & Backup"]:
            b = tk.Button(side, text="  ◈  " + name, anchor="w", bg="#10172a", fg=TEXT, activebackground="#282143", activeforeground="white", relief="flat", bd=0, padx=14, pady=12, font=("Segoe UI", 10), command=lambda n=name: self.show_page(n), cursor="hand2")
            b.pack(fill="x", padx=9, pady=2)
        # Animated bear companion: a gentle floating motion, never obstructing controls.
        bear_wrap = tk.Frame(side, bg="#171c35", highlightbackground="#34265b", highlightthickness=1)
        bear_wrap.pack(side="bottom", fill="x", padx=12, pady=(8, 12))
        self.mascot_canvas = tk.Canvas(bear_wrap, width=190, height=150, bg="#171c35", highlightthickness=0)
        self.mascot_canvas.pack(pady=(7, 0))
        try:
            from PIL import Image, ImageTk
            img = Image.open(ASSET_DIR / "xqtl_bear.png").convert("RGBA")
            img.thumbnail((178, 145), Image.Resampling.LANCZOS)
            self.mascot_photo = ImageTk.PhotoImage(img)
            self._mascot_item = self.mascot_canvas.create_image(95, 80, image=self.mascot_photo)
            self.after(80, self._animate_mascot)
        except Exception:
            self.mascot_canvas.create_text(95, 65, text="ʕ•ᴥ•ʔ", fill="#c4b5fd", font=("Segoe UI", 38, "bold"))
        tk.Label(bear_wrap, text="BYTE  •  YOUR PC BUDDY", bg="#171c35", fg="#c4b5fd", font=("Segoe UI", 8, "bold")).pack(pady=(0, 3))
        tk.Label(bear_wrap, text="I'll help keep your setup\nhealthy and game-ready.", bg="#171c35", fg=MUTED, font=("Segoe UI", 8), justify="center").pack(pady=(0, 10))
        tk.Label(side, text="SAFE BY DESIGN  •  REVERSIBLE\nNo hidden tweaks. No security disabling.", bg="#10172a", fg="#7886a5", justify="left", font=("Segoe UI", 8)).pack(anchor="w", padx=17, pady=(0, 12))

    def _animate_mascot(self):
        if not self.mascot_canvas or not self.mascot_canvas.winfo_exists():
            return
        self._mascot_y += self._mascot_direction
        if self._mascot_y >= 13 or self._mascot_y <= 3:
            self._mascot_direction *= -1
        try:
            self.mascot_canvas.coords(self._mascot_item, 95, 75 + self._mascot_y)
        except Exception:
            pass
        self.after(90, self._animate_mascot)

    def clear(self):
        for w in self.content.winfo_children(): w.destroy()

    def heading(self, title, subtitle):
        tk.Label(self.content, text=title, bg=BG, fg=TEXT, font=("Segoe UI", 23, "bold")).pack(anchor="w")
        tk.Label(self.content, text=subtitle, bg=BG, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 20))

    def card(self, parent, title, value, note=""):
        f=tk.Frame(parent,bg=PANEL,highlightbackground="#26314d",highlightthickness=1)
        tk.Label(f,text=title.upper(),bg=PANEL,fg=MUTED,font=("Segoe UI",9,"bold")).pack(anchor="w",padx=16,pady=(14,4))
        tk.Label(f,text=value,bg=PANEL,fg=TEXT,font=("Segoe UI",17,"bold")).pack(anchor="w",padx=16)
        if note: tk.Label(f,text=note,bg=PANEL,fg=MUTED,font=("Segoe UI",8)).pack(anchor="w",padx=16,pady=(3,14))
        return f

    def show_page(self, page):
        self.clear()
        getattr(self, "page_" + page.lower().replace(" ", "_").replace("&", "and").replace("__", "_"))()

    def page_dashboard(self):
        self.heading("Welcome to XQTL", "Your PC, understood. Your settings, always under your control.")
        hero=tk.Frame(self.content,bg="#191b38",highlightbackground="#3b2d67",highlightthickness=1); hero.pack(fill="x",pady=(0,18))
        copy=tk.Frame(hero,bg="#191b38"); copy.pack(side="left",fill="both",expand=True,padx=22,pady=22)
        tk.Label(copy,text="LET'S GET YOUR PC GAME-READY",bg="#191b38",fg="#c4b5fd",font=("Segoe UI",10,"bold")).pack(anchor="w")
        tk.Label(copy,text="Diagnose first.\nOptimize with confidence.",bg="#191b38",fg=TEXT,font=("Segoe UI",22,"bold"),justify="left").pack(anchor="w",pady=(7,8))
        tk.Label(copy,text="Byte says: I'll look for likely bottlenecks and explain what each setting does before you change it.",bg="#191b38",fg="#b7c2dc",font=("Segoe UI",10),wraplength=570,justify="left").pack(anchor="w")
        tk.Button(copy,text="  START PC SCAN  →",command=lambda:self.show_page("Optimizer"),bg=ACCENT,fg="white",activebackground="#a78bfa",relief="flat",font=("Segoe UI",10,"bold"),padx=16,pady=11,cursor="hand2").pack(anchor="w",pady=(16,0))
        row=tk.Frame(self.content,bg=BG); row.pack(fill="x")
        vals=[("OPERATING SYSTEM",platform.system()+" "+platform.release(),platform.version()[:38]),("PROCESSOR",platform.processor() or "Not reported","Hardware identification"),("COMPUTER",platform.node(),platform.machine())]
        for t,v,n in vals: self.card(row,t,v,n).pack(side="left",fill="both",expand=True,padx=(0,12))
        box=tk.Frame(self.content,bg=PANEL,highlightbackground="#26314d",highlightthickness=1); box.pack(fill="x",pady=18)
        tk.Label(box,text="QUICK ACCESS",bg=PANEL,fg=TEXT,font=("Segoe UI",12,"bold")).pack(anchor="w",padx=18,pady=(15,10))
        actions=tk.Frame(box,bg=PANEL); actions.pack(fill="x",padx=14,pady=(0,15))
        for label,fn in [("Run diagnostics",lambda:self.show_page("Diagnostics")),("System info",lambda:self.show_page("System Info")),("Review cleanup",lambda:self.show_page("Cleanup")),("Export report",self.export_report)]:
            tk.Button(actions,text=label,command=fn,bg="#26314d",fg=TEXT,activebackground=ACCENT,activeforeground="white",relief="flat",padx=14,pady=11,cursor="hand2").pack(side="left",padx=4)
        note=tk.Frame(self.content,bg="#171f31",highlightbackground="#34445e",highlightthickness=1); note.pack(fill="x")
        tk.Label(note,text="BUILT AROUND YOUR SAFETY",bg="#171f31",fg="#a5f3c5",font=("Segoe UI",9,"bold")).pack(anchor="w",padx=16,pady=(12,4))
        tk.Label(note,text="XQTL never disables Defender or Firewall, never overclocks, and does not delete files. System changes require confirmation and are recorded for undo. Performance gains are measured, never promised.",bg="#171f31",fg=TEXT,wraplength=850,justify="left",font=("Segoe UI",9)).pack(anchor="w",padx=16,pady=(0,13))

    def state_file(self):
        base = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "XQTL Optimision"
        base.mkdir(parents=True, exist_ok=True)
        return base / "recovery_state.json"

    def load_state(self):
        f = self.state_file()
        if f.exists():
            try: return json.loads(f.read_text(encoding="utf-8"))
            except Exception: return {"registry": [], "power_scheme": None}
        return {"registry": [], "power_scheme": None}

    def save_state(self, state):
        self.state_file().write_text(json.dumps(state, indent=2), encoding="utf-8")

    def set_reg_dword_reversible(self, key_path, value_name, new_value):
        if os.name != "nt": raise RuntimeError("Windows only")
        import winreg
        state = self.load_state()
        if not any(x.get("key") == key_path and x.get("name") == value_name for x in state["registry"]):
            existed, old_value, old_type = False, None, winreg.REG_DWORD
            try:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_READ) as key:
                    old_value, old_type = winreg.QueryValueEx(key, value_name); existed = True
            except FileNotFoundError: pass
            state["registry"].append({"key": key_path, "name": value_name, "existed": existed, "value": old_value, "type": old_type})
            self.save_state(state)
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE) as key:
            winreg.SetValueEx(key, value_name, 0, winreg.REG_DWORD, int(new_value))

    def page_optimizer(self):
        self.heading("Optimizer & Bottleneck Check", "Scan first. Every offered system change is recorded so XQTL can restore the previous value.")
        summary = tk.Label(self.content, text="Ready to scan Windows for common gaming-performance bottlenecks.", bg=PANEL, fg=TEXT, padx=16, pady=14, anchor="w", justify="left", wraplength=820)
        summary.pack(fill="x", pady=(0,12))
        out = tk.Text(self.content, bg=PANEL, fg=TEXT, relief="flat", font=("Consolas",10), height=17, wrap="word")
        out.pack(fill="both", expand=True)
        def scan():
            if os.name != "nt":
                self.after(0, lambda: out.insert("end", "Run this scan on Windows 10/11.")); return
            findings=[]
            try:
                raw=run_ps("$p=Get-CimInstance Win32_OperatingSystem; $cpu=Get-CimInstance Win32_Processor | Select-Object -First 1; $d=Get-CimInstance Win32_LogicalDisk | Where-Object DeviceID -eq 'C:'; [pscustomobject]@{RAMFreeMB=[math]::Round($p.FreePhysicalMemory/1024); RAMTotalGB=[math]::Round($p.TotalVisibleMemorySize/1MB,1); DiskFreeGB=[math]::Round($d.FreeSpace/1GB,1); DiskSizeGB=[math]::Round($d.Size/1GB,1); CPU=$cpu.Name} | ConvertTo-Json -Compress",30)
                data=json.loads(raw) if raw.startswith('{') else {}
                if data:
                    free=data.get('DiskFreeGB'); size=data.get('DiskSizeGB'); ram=data.get('RAMFreeMB')
                    findings.append(f"C: drive: {free} GB free of {size} GB. " + ("LOW SPACE: below 15% free can contribute to update, paging and game-install problems." if size and free/size < .15 else "No low-space warning from this simple threshold."))
                    findings.append(f"Available physical memory: {ram} MB. " + ("LOW AVAILABLE RAM: background apps may cause paging/stutter; inspect apps before closing anything." if ram is not None and ram < 1500 else "No immediate low-memory warning."))
                    findings.append(f"CPU detected: {data.get('CPU','Unknown')}")
            except Exception as e: findings.append("Hardware counters unavailable: "+str(e))
            try:
                active=run_ps("powercfg /getactivescheme")
                findings.append("Power plan: "+(active or "Could not read"))
                if "balanced" in active.lower(): findings.append("POSSIBLE TUNING: Balanced mode prioritizes efficiency. On a plugged-in desktop, a performance plan may reduce power-saving transitions, but can increase heat and power use; it is not guaranteed to raise FPS.")
            except Exception: pass
            try:
                import winreg
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\GameBar") as k:
                    gm=winreg.QueryValueEx(k,"AllowAutoGameMode")[0]
                findings.append(f"Windows Game Mode auto setting: {gm} (1=enabled).")
                if gm != 1: findings.append("POSSIBLE TUNING: Windows Game Mode is not enabled. Enabling it is reversible and may help Windows prioritize games on supported systems.")
            except Exception: findings.append("Windows Game Mode setting: not explicitly configured / unreadable.")
            try:
                with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"System\GameConfigStore") as k:
                    cap=winreg.QueryValueEx(k,"GameDVR_Enabled")[0]
                findings.append(f"Background Game DVR capture: {cap} (0=off, 1=on).")
                if cap == 1: findings.append("OPTIONAL: Background recording can use CPU, GPU and disk resources. Turn it off only if you do not use Xbox/Game Bar captures.")
            except Exception: findings.append("Background Game DVR setting: not explicitly configured / unreadable.")
            try:
                startup=run_ps("(Get-CimInstance Win32_StartupCommand | Measure-Object).Count")
                findings.append(f"Startup entries reported by Windows: {startup}. Too many auto-start apps can increase boot time and background resource use; review entries individually.")
            except Exception: pass
            text="SCAN TIME: "+datetime.now().isoformat(timespec="seconds")+"\n\n"+"\n\n".join(findings)+"\n\nNOTE: These are indicators, not proof of the cause of low FPS. GPU temperature/throttling, driver versions, game settings, network routing and per-game CPU/GPU limits require separate testing."
            self.after(0, lambda: (out.delete("1.0","end"), out.insert("end",text), summary.config(text="Scan complete. Review each finding before applying an optional change.")))
        def apply_gamemode():
            if os.name != "nt": return messagebox.showerror("Windows only","This change requires Windows.")
            if not messagebox.askyesno("Enable Game Mode", "Set the current user's Windows Game Mode preference to enabled? The previous registry value will be backed up for Undo."): return
            try:
                self.set_reg_dword_reversible(r"Software\Microsoft\GameBar", "AllowAutoGameMode", 1)
                self.set_reg_dword_reversible(r"Software\Microsoft\GameBar", "AutoGameModeEnabled", 1)
                messagebox.showinfo("Applied", "Game Mode preference enabled. A restart or sign-out may be needed. Use Undo changes to restore prior values.")
            except Exception as e: messagebox.showerror("Could not apply",str(e))
        def apply_capture():
            if os.name != "nt": return messagebox.showerror("Windows only","This change requires Windows.")
            if not messagebox.askyesno("Disable background capture", "Turn off background Game DVR capture for this Windows user? Xbox/Game Bar background recording may stop. The original values will be backed up for Undo."): return
            try:
                self.set_reg_dword_reversible(r"System\GameConfigStore", "GameDVR_Enabled", 0)
                self.set_reg_dword_reversible(r"Software\Microsoft\Windows\CurrentVersion\GameDVR", "AppCaptureEnabled", 0)
                messagebox.showinfo("Applied", "Background capture preference disabled. Use Undo changes to restore prior values.")
            except Exception as e: messagebox.showerror("Could not apply",str(e))
        def power_plan():
            if os.name != "nt": return messagebox.showerror("Windows only","This change requires Windows.")
            if not messagebox.askyesno("High performance power plan", "Switch to Windows High performance power plan if available? This can increase power use, fan noise and heat. XQTL will save the current plan for Undo. No FPS gain is guaranteed."): return
            try:
                state=self.load_state()
                if not state.get("power_scheme"):
                    current=run_ps("(powercfg /getactivescheme) -replace '.*GUID:\\s*([a-fA-F0-9-]+).*','$1'")
                    if not current or len(current.strip()) < 30: raise RuntimeError("Could not read current power plan GUID")
                    state["power_scheme"]=current.strip(); self.save_state(state)
                run_ps("powercfg /setactive SCHEME_MAX")
                check=run_ps("powercfg /getactivescheme")
                # Compare the canonical plan GUID, not its display name (which is localized).
                high_performance_guid="8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c"
                if high_performance_guid not in check.lower():
                    raise RuntimeError("Windows did not confirm the High performance plan. It may be unavailable or blocked on this PC.")
                messagebox.showinfo("Applied", "High performance plan activated. Use Undo changes to return to your previous plan.")
            except Exception as e: messagebox.showerror("Could not apply",str(e))
        def undo():
            if os.name != "nt": return messagebox.showerror("Windows only","Undo is available on Windows.")
            if not messagebox.askyesno("Undo XQTL changes", "Restore all registry values and the power plan previously recorded by XQTL?"): return
            try:
                import winreg
                state=self.load_state(); restored=[]; failed=[]
                for item in reversed(state.get("registry", [])):
                    try:
                        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER,item["key"],0,winreg.KEY_SET_VALUE) as k:
                            if item["existed"]: winreg.SetValueEx(k,item["name"],0,item["type"],item["value"])
                            else:
                                try: winreg.DeleteValue(k,item["name"])
                                except FileNotFoundError: pass
                        restored.append(item["key"]+"\\"+item["name"])
                    except Exception as e:
                        failed.append(item); restored.append("FAILED: "+item["key"]+"\\"+item["name"]+" — "+str(e))
                power_failed = state.get("power_scheme")
                if power_failed:
                    run_ps("powercfg /setactive "+power_failed)
                    check=run_ps("powercfg /getactivescheme")
                    if power_failed.lower() in check.lower():
                        restored.append("Previous power plan restored and verified."); power_failed=None
                    else: restored.append("FAILED: Previous power plan could not be verified; backup retained.")
                # Keep any failed recovery data so the user can retry Undo later.
                self.save_state({"registry":failed,"power_scheme":power_failed,"last_undo":datetime.now().isoformat()})
                messagebox.showinfo("Undo finished", "Restored entries:\n"+"\n".join(restored[:15])+"\n\nFailed recovery items remain backed up for another attempt. If another utility changed the same settings, review them manually.")
            except Exception as e: messagebox.showerror("Undo failed",str(e))
        bar=tk.Frame(self.content,bg=BG); bar.pack(fill="x",pady=12)
        buttons=[("SCAN PC",lambda:threading.Thread(target=scan,daemon=True).start()),("ENABLE GAME MODE",apply_gamemode),("DISABLE BACKGROUND CAPTURE",apply_capture),("HIGH PERFORMANCE PLAN",power_plan),("UNDO XQTL CHANGES",undo)]
        for label,fn in buttons: tk.Button(bar,text=label,command=fn,bg=(ACCENT if label=="SCAN PC" else "#26314d"),fg="white",relief="flat",padx=10,pady=9).pack(side="left",padx=(0,6))
        tk.Label(self.content,text="Safety: XQTL does not overclock, change voltages/fan curves, disable Defender/firewall, kill processes, delete files, or edit undocumented kernel/driver settings. Reboot after changes if Windows requests it.",bg=BG,fg=MUTED,wraplength=830,justify="left").pack(anchor="w",pady=4)

    def page_system_info(self):
        self.heading("System Information", "Read-only hardware and operating-system details.")
        out=tk.Text(self.content,bg=PANEL,fg=TEXT,insertbackground=TEXT,relief="flat",font=("Consolas",10),wrap="word",height=20)
        out.pack(fill="both",expand=True)
        lines=[f"Computer: {platform.node()}",f"OS: {platform.platform()}",f"Architecture: {platform.machine()}",f"Processor: {platform.processor() or 'Not reported'}",f"Python runtime: {platform.python_version()}",f"Admin rights: {'Yes' if is_admin() else 'No'}"]
        if os.name=="nt":
            try:
                extra=run_ps("Get-CimInstance Win32_ComputerSystem | Select-Object Manufacturer,Model,TotalPhysicalMemory | ConvertTo-Json -Compress")
                data=json.loads(extra) if extra.startswith("{") else {}
                if data:
                    lines += [f"Manufacturer: {data.get('Manufacturer','')}",f"Model: {data.get('Model','')}",f"Installed RAM: {round(int(data.get('TotalPhysicalMemory',0))/1024**3,1)} GB"]
                gpu=run_ps("Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name")
                lines += ["Graphics:\n"+gpu]
                disks=run_ps("Get-CimInstance Win32_LogicalDisk -Filter 'DriveType=3' | ForEach-Object { '{0}  {1:N1} GB free / {2:N1} GB' -f $_.DeviceID,($_.FreeSpace/1GB),($_.Size/1GB) }")
                lines += ["Drives:\n"+disks]
            except Exception as e: lines.append("Additional hardware details unavailable: "+str(e))
        out.insert("1.0","\n\n".join(lines)); out.configure(state="disabled")

    def page_diagnostics(self):
        self.heading("Diagnostics", "Run basic checks without changing system settings.")
        out=tk.Text(self.content,bg=PANEL,fg=TEXT,relief="flat",font=("Consolas",10),height=18,wrap="word"); out.pack(fill="both",expand=True)
        def run():
            self.after(0, lambda: (out.configure(state="normal"), out.delete("1.0","end"), out.insert("end","Running checks...\n")))
            results=[]
            results.append("Timestamp: "+datetime.now().isoformat(timespec="seconds"))
            results.append("OS: "+platform.platform())
            results.append("Hostname: "+socket.gethostname())
            try:
                s=socket.create_connection(("1.1.1.1",53),timeout=3); s.close(); results.append("Internet connectivity: PASS (Cloudflare DNS reachable)")
            except Exception: results.append("Internet connectivity: Could not reach 1.1.1.1:53")
            if os.name=="nt":
                for title,cmd in [("Windows version","(Get-ComputerInfo | Select-Object WindowsProductName,WindowsVersion,OsBuildNumber | Format-List | Out-String)"),("Disk health summary","Get-PhysicalDisk | Select-Object FriendlyName,HealthStatus,OperationalStatus | Format-Table -AutoSize | Out-String")]:
                    try: results.append(title+":\n"+(run_ps(cmd,30) or "No data returned"))
                    except Exception as e: results.append(title+": unavailable - "+str(e))
            else: results.append("Windows-specific checks skipped (not running on Windows).")
            report="\n\n".join(results)
            def finish():
                if not out.winfo_exists(): return
                out.configure(state="normal"); out.delete("1.0","end"); out.insert("end",report); out.configure(state="disabled")
            self.after(0, finish)
        tk.Button(self.content,text="RUN DIAGNOSTICS",command=lambda:threading.Thread(target=run,daemon=True).start(),bg=ACCENT,fg="white",relief="flat",padx=18,pady=10).pack(anchor="w",pady=12)

    def page_game_mode(self):
        self.heading("Game Mode", "A safe checklist for preparing Windows before gaming.")
        items=[("Close unused apps", "Close programs you recognize and do not need during play."),("Use Windows Game Mode", "Settings → Gaming → Game Mode. Availability depends on your Windows version."),("Update graphics drivers", "Use your GPU manufacturer's official app or website."),("Check display refresh rate", "Settings → System → Display → Advanced display."),("Keep adequate free disk space", "Avoid deleting game files or shader caches blindly."),("Measure before and after", "Use the same game, scene and settings for a fair comparison.")]
        for title,desc in items:
            f=tk.Frame(self.content,bg=PANEL); f.pack(fill="x",pady=5)
            tk.Label(f,text="✓",bg=PANEL,fg="#a78bfa",font=("Segoe UI",16,"bold")).pack(side="left",padx=16)
            inner=tk.Frame(f,bg=PANEL); inner.pack(side="left",fill="x",expand=True,pady=10)
            tk.Label(inner,text=title,bg=PANEL,fg=TEXT,font=("Segoe UI",11,"bold")).pack(anchor="w")
            tk.Label(inner,text=desc,bg=PANEL,fg=MUTED,font=("Segoe UI",9),wraplength=750,justify="left").pack(anchor="w")
        tk.Label(self.content,text="No automatic priority changes or background process killing are applied.",bg=BG,fg=MUTED,font=("Segoe UI",9)).pack(anchor="w",pady=12)

    def page_cleanup(self):
        self.heading("Temporary File Cleanup", "Review the Windows user temporary folder before deleting anything.")
        path=Path(tempfile.gettempdir())
        info=tk.Label(self.content,text=f"Target folder: {path}",bg=BG,fg=MUTED,wraplength=800,justify="left"); info.pack(anchor="w",pady=(0,12))
        status=tk.Label(self.content,text="Press Scan to estimate removable temporary files.",bg=PANEL,fg=TEXT,padx=16,pady=18,anchor="w"); status.pack(fill="x")
        def scan():
            total=0; count=0; errors=0
            for root,dirs,files in os.walk(path):
                dirs[:]=[d for d in dirs if d not in ("..",)]
                for fn in files:
                    try: p=Path(root)/fn; total+=p.stat().st_size; count+=1
                    except (OSError,PermissionError): errors+=1
            self.cleanup_bytes=total
            self.after(0, lambda: status.config(text=f"Found {count:,} files • {total/1024**2:.1f} MB total • {errors} inaccessible items\nScan only — nothing has been deleted.") if status.winfo_exists() else None)
        def clean():
            messagebox.showinfo("Scan only", "Deletion is disabled in XQTL because deleted files cannot be reliably restored.")
        bar=tk.Frame(self.content,bg=BG); bar.pack(anchor="w",pady=12)
        tk.Button(bar,text="SCAN ONLY",command=lambda:threading.Thread(target=scan,daemon=True).start(),bg="#26314d",fg=TEXT,relief="flat",padx=18,pady=10).pack(side="left",padx=(0,8))
        tk.Button(bar,text="DELETE DISABLED",command=clean,bg="#26314d",fg=MUTED,relief="flat",padx=18,pady=10,state="disabled").pack(side="left")
        tk.Label(self.content,text="This targets only the current user's TEMP directory. It does not touch Downloads, browser profiles, game folders, drivers, or Windows system files.",bg=BG,fg=MUTED,wraplength=800,justify="left").pack(anchor="w",pady=8)

    def page_startup_apps(self):
        self.heading("Startup Apps", "Read-only inventory of common Windows startup locations.")
        tree=ttk.Treeview(self.content,columns=("location","command"),show="headings")
        tree.heading("location",text="STARTUP ENTRY"); tree.heading("command",text="COMMAND / LOCATION")
        tree.column("location",width=240); tree.column("command",width=600)
        tree.pack(fill="both",expand=True)
        def load():
            tree.delete(*tree.get_children())
            if os.name!="nt": tree.insert("","end",values=("Unavailable","Windows only")); return
            ps="Get-CimInstance Win32_StartupCommand | Select-Object Name,Command,Location | ConvertTo-Json -Depth 3"
            def worker():
                try:
                    raw=run_ps(ps,30); data=json.loads(raw) if raw else []
                    if isinstance(data,dict): data=[data]
                    rows=[(x.get("Name",""),str(x.get("Command",""))[:220]) for x in data] or [("No entries returned","")]
                except Exception as e: rows=[("Could not load",str(e))]
                def finish():
                    if tree.winfo_exists():
                        tree.delete(*tree.get_children())
                        for row in rows: tree.insert("","end",values=row)
                self.after(0,finish)
            threading.Thread(target=worker,daemon=True).start()
        tk.Button(self.content,text="REFRESH INVENTORY",command=load,bg=ACCENT,fg="white",relief="flat",padx=16,pady=9).pack(anchor="w",pady=10)
        load()
        tk.Label(self.content,text="This page does not disable or remove startup items. Verify an entry before changing it in Windows Settings.",bg=BG,fg=MUTED).pack(anchor="w",pady=5)

    def page_network_tools(self):
        self.heading("Network Tools", "Basic connectivity checks and local network information.")
        out=tk.Text(self.content,bg=PANEL,fg=TEXT,relief="flat",font=("Consolas",10),height=18); out.pack(fill="both",expand=True)
        def check():
            lines=["Hostname: "+socket.gethostname()]
            try: lines.append("Local IP addresses: "+", ".join(sorted({x[4][0] for x in socket.getaddrinfo(socket.gethostname(),None)})))
            except Exception as e: lines.append("Local IP lookup: "+str(e))
            for host in ["1.1.1.1","8.8.8.8"]:
                start=time.perf_counter()
                try:
                    s=socket.create_connection((host,53),timeout=3); s.close(); lines.append(f"{host}: reachable ({(time.perf_counter()-start)*1000:.0f} ms TCP connection time)")
                except Exception: lines.append(host+": unreachable / blocked")
            if os.name=="nt":
                try: lines.append("\nDNS configuration:\n"+run_ps("Get-DnsClientServerAddress -AddressFamily IPv4 | Format-Table -AutoSize | Out-String"))
                except Exception: pass
            report="\n".join(lines)
            def finish():
                if out.winfo_exists(): out.delete("1.0","end"); out.insert("end",report)
            self.after(0,finish)
        tk.Button(self.content,text="TEST CONNECTION",command=lambda:threading.Thread(target=check,daemon=True).start(),bg=ACCENT,fg="white",relief="flat",padx=16,pady=10).pack(anchor="w",pady=12)

    def page_restore_and_backup(self):
        self.heading("Restore & Backup", "Create a Windows restore point before making major system changes.")
        status=tk.Label(self.content,text=("Administrator rights are required to create a restore point." if not is_admin() else "Administrator session detected."),bg=PANEL,fg=TEXT,padx=16,pady=16,anchor="w")
        status.pack(fill="x",pady=(0,14))
        def restore():
            if os.name!="nt": messagebox.showerror("Windows only","System Restore is available on Windows 10/11."); return
            if not is_admin():
                messagebox.showwarning("Run as administrator","Close this app, then right-click it and choose Run as administrator."); return
            if not messagebox.askyesno("Create restore point","Create a Windows system restore point named 'XQTL Optimision Safety Backup'? This may take a few minutes."): return
            status.config(text="Creating restore point... please wait."); self.update_idletasks()
            def worker():
                try:
                    result=run_ps("Checkpoint-Computer -Description 'XQTL Optimision Safety Backup' -RestorePointType 'MODIFY_SETTINGS'",90)
                    self.after(0,lambda:status.config(text="Restore point request completed. "+(result or "Windows did not return additional details.")))
                except Exception as e: self.after(0,lambda:status.config(text="Restore point failed: "+str(e)))
            threading.Thread(target=worker,daemon=True).start()
        tk.Button(self.content,text="CREATE WINDOWS RESTORE POINT",command=restore,bg=ACCENT,fg="white",relief="flat",padx=18,pady=12).pack(anchor="w",pady=8)
        tk.Label(self.content,text="A restore point is not a full personal-file backup and may be unavailable if System Protection is disabled or Windows has reached its restore-point limit. Keep separate backups of important files.",bg=BG,fg=MUTED,wraplength=800,justify="left").pack(anchor="w",pady=10)
        tk.Button(self.content,text="EXPORT SYSTEM REPORT",command=self.export_report,bg="#26314d",fg=TEXT,relief="flat",padx=18,pady=10).pack(anchor="w",pady=10)

    def export_report(self):
        lines=[APP_NAME, "Generated: "+datetime.now().isoformat(timespec="seconds"), "", "SYSTEM", f"Computer: {platform.node()}", f"OS: {platform.platform()}", f"Architecture: {platform.machine()}", f"Processor: {platform.processor()}", f"Admin: {is_admin()}"]
        if os.name=="nt":
            try: lines += ["", "GPU:", run_ps("Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name")]
            except Exception: pass
        target=filedialog.asksaveasfilename(defaultextension=".txt",filetypes=[("Text report","*.txt")],initialfile="XQTL-System-Report.txt")
        if target:
            try:
                Path(target).write_text("\n".join(lines),encoding="utf-8")
                messagebox.showinfo("Report saved",f"System report saved to:\n{target}")
            except Exception as e: messagebox.showerror("Save failed",str(e))


if __name__ == "__main__":
    if os.name != "nt":
        print("XQTL Optimision is designed for Windows 10/11.")
    app=UtilityApp()
    app.mainloop()

