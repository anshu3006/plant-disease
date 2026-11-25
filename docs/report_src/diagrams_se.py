"""Draws every figure for the Software Engineering report into ./fig (300 dpi PNG)."""
import datetime as dt
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, FancyBboxPatch, Rectangle

import phase2_diagrams as p2  # helpers + Phase-II diagrams (architecture, DFDs, sequences, data model)
from phase2_diagrams import (AMBER, BLUE, EDGE, GREEN, GREY, INK, PLAIN, VIOLET, arrow, box, canvas,
                             container, save, sequence)

HERE = os.path.dirname(os.path.abspath(__file__))
RED = "#f9dcd9"


# ---------------------------------------------------------------- use case diagram
def use_case():
    fig, ax = canvas(10, 9.4)

    def actor(x, y, name):
        ax.add_patch(plt.Circle((x, y + 7.5), 1.6, fc=PLAIN, ec=EDGE, lw=1.3))
        ax.plot([x, x], [y + 5.9, y + 2.2], color=EDGE, lw=1.3)
        ax.plot([x - 2.4, x + 2.4], [y + 4.6, y + 4.6], color=EDGE, lw=1.3)
        ax.plot([x, x - 2], [y + 2.2, y - 0.6], color=EDGE, lw=1.3)
        ax.plot([x, x + 2], [y + 2.2, y - 0.6], color=EDGE, lw=1.3)
        ax.text(x, y - 3, name, ha="center", va="center", fontsize=10.5, fontweight="bold")

    ax.add_patch(Rectangle((17, 2), 66, 89, fc="#f7f9fc", ec=GREY, lw=1.2))
    ax.text(50, 88.5, "IPFS Blockchain File Sharing System", ha="center", fontsize=11.5, fontweight="bold")

    ucs = {
        "register": (32, 84, "Register user attributes"),
        "login": (68, 84, "Sign in with wallet"),
        "upload": (32, 73, "Upload encrypted file"),
        "encrypt": (68, 75, "Encrypt & store on IPFS"),
        "policy": (32, 64, "Set / update policy"),
        "download": (68, 66, "Download file"),
        "grant": (32, 55, "Grant access (timed)"),
        "verify": (68, 57, "Verify integrity"),
        "revoke": (32, 46, "Revoke access"),
        "request": (68, 48, "Request access by ID"),
        "version": (32, 37, "Upload new version"),
        "rotate": (68, 39, "Rotate key"),
        "delegate": (32, 28, "Delegate management"),
        "history": (68, 30, "View version history"),
        "manage": (68, 21, "Manage as delegate"),
        "audit": (45, 10, "View audit log"),
    }
    for k, (x, y, t) in ucs.items():
        ax.add_patch(Ellipse((x, y), 27, 6.4, fc=BLUE, ec=EDGE, lw=1.1))
        ax.text(x, y, t, ha="center", va="center", fontsize=9.6)

    actor(7, 78, "Admin")
    actor(7, 40, "File Owner")
    actor(93, 70, "Requester")
    actor(93, 12, "Delegate")

    def link(p, q):
        ax.plot([p[0], q[0]], [p[1], q[1]], color=EDGE, lw=0.9)

    L = lambda k: (ucs[k][0] - 13.5, ucs[k][1])
    R = lambda k: (ucs[k][0] + 13.5, ucs[k][1])
    link((9.5, 82), L("register"))
    for k in ["upload", "policy", "grant", "revoke", "version", "delegate"]:
        link((9.5, 44), L(k) if k != "history" else (ucs[k][0] - 13.5, ucs[k][1] - 1))
    link((9.5, 44), (ucs["audit"][0] - 12, ucs["audit"][1] + 1.5))
    for k in ["login", "download", "request"]:
        link((90.5, 74), R(k))
    for k in ["manage", "rotate"]:
        link((90.5, 16), R(k))
    link((90.5, 16), (ucs["audit"][0] + 13.5, ucs["audit"][1]))

    def rel(a, b, label, sa, sb):
        (x1, y1, _), (x2, y2, _) = ucs[a], ucs[b]
        arrow(ax, sa, sb, ls=(0, (4, 2)), lw=1)
        ax.text((sa[0] + sb[0]) / 2, (sa[1] + sb[1]) / 2 + 1.7, label, ha="center", fontsize=8.5, color=GREY,
                fontstyle="italic", bbox=dict(fc="white", ec="none", pad=0.2))

    rel("upload", "encrypt", "«include»", R("upload"), (ucs["encrypt"][0] - 13.5, ucs["encrypt"][1] - 0.5))
    rel("download", "verify", "«include»", (68, 62.8), (68, 60.2))
    rel("rotate", "revoke", "«extend»", L("rotate"), R("revoke"))
    ax.text(50, 3.6, "All use cases require Sign in with wallet (precondition for every actor).", ha="center",
            fontsize=8.8, color=GREY, fontstyle="italic")
    save(fig, "uc_diagram.png")


# ---------------------------------------------------------------- activity diagram helper
def activity(name, title, steps, height):
    """steps: ("act", text) | ("dec", question, no_label, no_result)"""
    fig, ax = canvas(8, height)
    W = 80
    cx = 34
    y = height * 10 - 4
    ax.text(W / 2, y, title, ha="center", fontsize=12, fontweight="bold")
    y -= 6
    ax.add_patch(plt.Circle((cx, y), 1.6, fc=INK, ec=INK))
    prev = y - 1.6
    y -= 8
    for s in steps:
        if s[0] == "act":
            arrow(ax, (cx, prev), (cx, y + 3))
            box(ax, cx - 18, y - 3, 36, 6, s[1], fc=PLAIN, fs=9.5, title_fs=9.5)
            prev = y - 3
            y -= 10
        else:
            _, q, no_label, no_result = s
            arrow(ax, (cx, prev), (cx, y + 4))
            ax.add_patch(plt.Polygon([(cx - 15, y), (cx, y + 4), (cx + 15, y), (cx, y - 4)], fc=AMBER, ec=EDGE, lw=1.1))
            ax.text(cx, y, q, ha="center", va="center", fontsize=9)
            arrow(ax, (cx + 15, y), (58, y), label=no_label, dy=1.6, fs=8.5)
            box(ax, 58, y - 3, 20, 6, no_result, fc=RED, fs=9, title_fs=9)
            ax.text(cx + 2, y - 6, "yes", fontsize=8.5)
            prev = y - 4
            y -= 11
    arrow(ax, (cx, prev), (cx, y + 2.2))
    ax.add_patch(plt.Circle((cx, y), 1.8, fc=PLAIN, ec=INK, lw=1.4))
    ax.add_patch(plt.Circle((cx, y), 1.1, fc=INK, ec=INK))
    ax.set_ylim(y - 4, height * 10)
    save(fig, name)


def activities():
    activity("act_upload.png", "Activity: Upload an encrypted file", [
        ("act", "Owner selects file and access policy"),
        ("dec", "Logged in and\nregistered?", "no", "Show error"),
        ("act", "Backend hashes file (SHA-256)"),
        ("act", "Generate key; AES-256-GCM encrypt"),
        ("act", "Add ciphertext to IPFS → CID"),
        ("act", "Store key wrapped with MASTER_KEY"),
        ("act", "Owner signs uploadFile in MetaMask"),
        ("dec", "Transaction\nconfirmed?", "rejected", "File not listed"),
        ("act", "Record file + version 1; emit events"),
    ], 10.6)
    activity("act_download.png", "Activity: Request and download a file", [
        ("act", "User requests file (Download / by ID)"),
        ("act", "Backend calls canAccess(file, user)"),
        ("dec", "Access\nallowed?", "no", "403 ACCESS DENIED"),
        ("act", "Fetch ciphertext from IPFS"),
        ("act", "Unwrap key; AES-GCM decrypt"),
        ("dec", "Tag valid and\nhash matches?", "no", "409 Tampered"),
        ("act", "Return original file (200)"),
    ], 8.8)
    activity("act_delegate.png", "Activity: Delegated grant", [
        ("act", "Owner delegates file to TA for T"),
        ("dec", "Delegate\nregistered?", "no", "Rejected"),
        ("act", "Contract stores delegation end time"),
        ("act", "TA opens Delegated to Me → Manage"),
        ("act", "TA grants access to a user"),
        ("dec", "Not self, not\nowner-revoked?", "no", "Rejected"),
        ("act", "Grant end = min(request, delegation end)"),
        ("act", "Grant ends at expiry or on removal"),
    ], 9.8)
    activity("act_rotate.png", "Activity: Key rotation (with optional revoke)", [
        ("act", "Owner/delegate chooses rotate (or revoke+rotate)"),
        ("dec", "Caller\nallowed?", "no", "403 Forbidden"),
        ("act", "Decrypt current version (old key)"),
        ("act", "New random key; re-encrypt; IPFS add"),
        ("act", "Store new key (old key kept)"),
        ("dec", "MetaMask tx\nconfirmed?", "rejected", "Old version stays"),
        ("act", "Contract appends version; KeyRotated"),
        ("act", "Delete old key; unpin old CID"),
    ], 9.8)


# ---------------------------------------------------------------- extra sequence diagrams
def sequences():
    p2.seq_login()
    p2.seq_upload()
    p2.seq_rotation()
    sequence(
        "fig_seq_download.png",
        ["User / Frontend", "Backend", "Smart contract", "IPFS"],
        [
            (0, 1, "GET /files/:id/download (JWT)"),
            (1, 1, "verify JWT → user address"),
            (1, 2, "canAccess(id, user)"),
            (2, 1, "true / false", "reply"),
            ("note", 1, "false → 403 ACCESS DENIED"),
            (1, 2, "getFile(id): CID, hash"),
            (1, 3, "cat(CID)"),
            (3, 1, "ciphertext", "reply"),
            (1, 1, "unwrap key; AES-GCM decrypt"),
            (1, 1, "SHA-256 = on-chain hash?"),
            (1, 0, "original file (200) or 409", "reply"),
        ],
        height=8.2,
    )
    sequence(
        "fig_seq_delegation.png",
        ["Owner", "Delegate (TA)", "Smart contract", "Student"],
        [
            (0, 2, "delegateManagement(file, TA, end)"),
            (2, 2, "store end time; ManagementDelegated"),
            (1, 2, "grantAccess(file, student)"),
            (2, 2, "cap at delegation end; AccessGranted"),
            (3, 2, "canAccess(file, student)"),
            (2, 3, "true (active delegated grant)", "reply"),
            ("note", 0, "owner removes delegation (or it expires)"),
            (0, 2, "revokeDelegation(file, TA)"),
            (3, 2, "canAccess(file, student)"),
            (2, 3, "false (maker no longer active)", "reply"),
        ],
        height=7.8,
    )


# ---------------------------------------------------------------- class diagram
def class_diagram():
    fig, ax = canvas(10, 9.6)

    def cls(x, y, w, name, attrs, ops, fc=BLUE):
        line = 2.75
        h = 4.6 + line * (len(attrs) + len(ops)) + 2.4
        ax.add_patch(Rectangle((x, y - h), w, h, fc=PLAIN, ec=EDGE, lw=1.2))
        ax.add_patch(Rectangle((x, y - 4.6), w, 4.6, fc=fc, ec=EDGE, lw=1.2))
        ax.text(x + w / 2, y - 2.3, name, ha="center", va="center", fontsize=10, fontweight="bold")
        yy = y - 6.2
        for a in attrs:
            ax.text(x + 1, yy, a, fontsize=8, family="Consolas", va="center")
            yy -= line
        ax.plot([x, x + w], [yy + 1.2, yy + 1.2], color=EDGE, lw=0.9)
        yy -= 0.6
        for o in ops:
            ax.text(x + 1, yy, o, fontsize=8, family="Consolas", va="center")
            yy -= line
        return (x, y - h, w, h)

    cls(30, 95, 40, "«contract» FileStorage",
        ["- admin: address", "- fileCount: uint256", "- users / files / fileVersions",
         "- grantExpiry, grantedBy, revoked", "- delegationExpiry"],
        ["+ registerUser(addr, role, dept, org)", "+ uploadFile(cid, name, hash, policy)",
         "+ updatePolicy / setFileActive", "+ grantAccess / grantTemporaryAccess",
         "+ revokeAccess / requestAccess", "+ delegateManagement / revokeDelegation",
         "+ rotateKey / revokeAndRotate / addVersion", "+ canAccess(id, user): bool  «view»"], fc=AMBER)
    cls(2, 47, 26, "BlockchainService", ["- contract (ethers)"],
        ["+ getFile / getUser", "+ canAccess / getVersions", "+ getAuditLog()"])
    cls(30, 47, 22, "EncryptionService", [],
        ["+ generateKey()", "+ encrypt(data, key)", "+ decrypt(data, key)", "+ sha256(data)"])
    cls(54, 47, 20, "IpfsService", ["- mode: auto|kubo|mock"], ["+ add(data)", "+ cat(cid)", "+ unpin(cid)"])
    cls(76, 47, 22, "KeyManager", ["- keys.json"], ["+ saveKey(cid, key)", "+ getKey(cid)", "+ deleteKey(cid)"])
    cls(2, 20, 30, "AuthController", ["- nonces: Map"], ["+ getNonce(address)", "+ verify(addr, sig): JWT"], fc=GREEN)
    cls(35, 20, 30, "File/VersionController", [],
        ["+ upload / download", "+ prepareRotation / commit", "+ uploadVersion / list"], fc=GREEN)
    cls(68, 20, 30, "AccessController", [], ["+ check(id): reason", "+ audit(filters)", "+ userAttributes"], fc=GREEN)
    for x in (15, 41, 64, 87):
        arrow(ax, (x, 47), (min(max(x, 34), 66), 52.4), ls=(0, (4, 2)), lw=0.9)
    ax.text(84, 58, "reads contract\n(view calls)", fontsize=8, color=GREY, ha="center")
    for x, tx in ((17, 15), (50, 41), (83, 87)):
        arrow(ax, (x, 20), (tx, 29.1), lw=0.9)
    ax.text(50, 1.5, "Controllers use the services; services read the contract.  Frontend components call the controllers (REST) and the contract (MetaMask).",
            ha="center", fontsize=8.5, color=GREY)
    save(fig, "class_diagram.png")


# ---------------------------------------------------------------- state diagrams
def states():
    fig, ax = canvas(10, 6.2)

    def st(x, y, t, fc=BLUE, w=20):
        ax.add_patch(FancyBboxPatch((x - w / 2, y - 3.2), w, 6.4, boxstyle="round,pad=0,rounding_size=2.5", fc=fc, ec=EDGE, lw=1.1))
        ax.text(x, y, t, ha="center", va="center", fontsize=9.5)

    def start(x, y):
        ax.add_patch(plt.Circle((x, y), 1.3, fc=INK))

    ax.text(2, 59, "(a) Access grant for a user on a file", fontsize=10.5, fontweight="bold")
    start(5, 48)
    st(22, 48, "No grant\n(policy decides)")
    st(52, 48, "Granted\n(until expiry)", fc=GREEN)
    st(82, 48, "Revoked", fc=RED)
    arrow(ax, (6.3, 48), (12, 48))
    arrow(ax, (32, 49.5), (42, 49.5), label="grant / grantTemporary", dy=2, fs=8.5)
    arrow(ax, (42, 46.5), (32, 46.5), label="expiry or delegation ends", dy=-2.9, fs=8.5)
    arrow(ax, (62, 48), (72, 48), label="revoke", dy=2, fs=8.5)
    ax.annotate("", xy=(70, 44.6), xytext=(30, 44.6),
                arrowprops=dict(arrowstyle="-|>", color=EDGE, lw=1, connectionstyle="arc3,rad=0.35"))
    ax.text(50, 36.5, "revoke (from No grant)", fontsize=8.5, ha="center")
    ax.annotate("", xy=(52, 51.4), xytext=(82, 51.4),
                arrowprops=dict(arrowstyle="-|>", color=EDGE, lw=1, connectionstyle="arc3,rad=0.4"))
    ax.text(67, 58.5, "grant again (owner)", fontsize=8.5, ha="center")

    ax.text(2, 27, "(b) Delegation and file version", fontsize=10.5, fontweight="bold")
    start(5, 16)
    st(22, 16, "Not delegated", w=18)
    st(48, 16, "Active delegate", fc=AMBER, w=18)
    st(74, 22, "Expired", fc=RED, w=14)
    st(74, 10, "Removed", fc=RED, w=14)
    arrow(ax, (6.3, 16), (13, 16))
    arrow(ax, (31, 16), (39, 16), label="delegate", dy=2, fs=8.5)
    arrow(ax, (57, 17.5), (67, 21), label="end time", dy=2, fs=8.5)
    arrow(ax, (57, 14.5), (67, 11), label="revokeDelegation", dy=-2.3, fs=8.5)
    ax.text(88, 6.5, "file: v1 → v2 → … (each\nrotation / new content\nappends a version)", fontsize=8.5, ha="center", color=GREY)
    save(fig, "state_diagram.png")


# ---------------------------------------------------------------- deployment diagram
def deployment():
    fig, ax = canvas(10, 5.2)
    container(ax, 2, 6, 30, 44, "«device» User's laptop – browser", fc="#f4f7fc")
    box(ax, 5, 30, 24, 11, "React app (Vite)", [":5173"], fc=BLUE, fs=9.5)
    box(ax, 5, 12, 24, 11, "MetaMask", ["keys, signing"], fc=BLUE, fs=9.5)
    container(ax, 36, 6, 30, 44, "«node» Node.js runtime", fc="#f4faf5")
    box(ax, 39, 30, 24, 11, "Express backend", [":5000"], fc=GREEN, fs=9.5)
    box(ax, 39, 12, 24, 11, "Data files", [".env, keys.json"], fc=PLAIN, fs=9.5)
    container(ax, 70, 6, 28, 44, "«node» Local services", fc="#fdf8ee")
    box(ax, 73, 30, 22, 11, "Hardhat node", [":8545, FileStorage"], fc=AMBER, fs=9.5)
    box(ax, 73, 12, 22, 11, "IPFS Kubo", [":5001 (fallback store)"], fc=AMBER, fs=9.5)
    arrow(ax, (29, 35.5), (39, 35.5), both=True, label="HTTP/JSON", dy=2.2, fs=8.5)
    arrow(ax, (63, 35.5), (73, 35.5), label="JSON-RPC", dy=2.2, fs=8.5)
    arrow(ax, (63, 17.5), (73, 17.5), both=True, label="HTTP API", dy=2.2, fs=8.5)
    arrow(ax, (17, 23), (17, 30), both=True)
    ax.annotate("", xy=(84, 41), xytext=(17, 23.2),
                arrowprops=dict(arrowstyle="-|>", color=EDGE, lw=1, ls=(0, (4, 2)), connectionstyle="arc3,rad=-0.25"))
    ax.text(50, 47.5, "signed transactions (JSON-RPC)", fontsize=8.5, ha="center", color=GREY)
    save(fig, "deployment.png")


# ---------------------------------------------------------------- SDLC model
def sdlc():
    fig, ax = canvas(10, 4.2)
    phases = ["Requirements", "Analysis &\nDesign", "Implementation", "Testing", "Review &\nRelease"]
    xs = [10, 29, 48, 67, 86]
    for x, t in zip(xs, phases):
        box(ax, x - 8, 22, 16, 9, t, fc=BLUE, fs=9.5, title_fs=9.5)
    for a, b in zip(xs, xs[1:]):
        arrow(ax, (a + 8, 26.5), (b - 8, 26.5))
    ax.annotate("", xy=(10, 31.2), xytext=(86, 31.2),
                arrowprops=dict(arrowstyle="-|>", color=EDGE, lw=1.2, connectionstyle="arc3,rad=0.25"))
    ax.text(48, 39, "repeat for each increment (feedback from review)", ha="center", fontsize=9.5, color=GREY)
    incs = [("Increment 1 (R1): core sharing", "16 Sep – 23 Oct"),
            ("Increment 2 (R2): delegation, re-keying", "24 – 27 Oct"),
            ("Increment 3 (R3): proposed features", "future")]
    for i, (t, d) in enumerate(incs):
        box(ax, 4 + i * 32, 4, 29, 10, t, [d], fc=[GREEN, AMBER, PLAIN][i], fs=9, title_fs=9)
    save(fig, "sdlc_model.png")


# ---------------------------------------------------------------- WBS tree
WBS = [
    ("1 Planning", ["1.1 Problem study", "1.2 Literature survey", "1.3 Synopsis"]),
    ("2 Requirements", ["2.1 User stories", "2.2 Story map", "2.3 SRS"]),
    ("3 Design", ["3.1 Architecture", "3.2 Contract design", "3.3 API & UI design"]),
    ("4 Core build", ["4.1 Smart contract", "4.2 Backend API", "4.3 Frontend", "4.4 Integration"]),
    ("5 Novelty", ["5.1 Delegation", "5.2 Key rotation", "5.3 Versioning"]),
    ("6 Testing", ["6.1 Unit tests", "6.2 End-to-end", "6.3 Bug fixes"]),
    ("7 Docs & review", ["7.1 Phase-II report", "7.2 PPT", "7.3 SE report"]),
]


def wbs():
    fig, ax = canvas(11, 5.6)
    box(ax, 35, 46, 40, 7, "IPFS Blockchain File Sharing (Mini Project)", fc=AMBER, fs=10, title_fs=10.5)
    n = len(WBS)
    w = 14.4
    gap = (110 - 4 - n * w) / (n - 1)
    ax.plot([2 + w / 2, 2 + w / 2 + (n - 1) * (w + gap)], [41, 41], color=EDGE, lw=1)
    ax.plot([55, 55], [46, 41], color=EDGE, lw=1)
    for i, (head, subs) in enumerate(WBS):
        x = 2 + i * (w + gap)
        ax.plot([x + w / 2, x + w / 2], [41, 38], color=EDGE, lw=1)
        box(ax, x, 32, w, 6, head, fc=BLUE, fs=9, title_fs=9)
        for j, s in enumerate(subs):
            y = 25 - j * 6.6
            ax.plot([x + 1.2, x + 1.2], [32, y + 2.4], color=GREY, lw=0.8)
            ax.plot([x + 1.2, x + 2.2], [y + 2.4, y + 2.4], color=GREY, lw=0.8)
            box(ax, x + 2.2, y, w - 2.2, 4.8, s, fc=PLAIN, fs=7.2, title_fs=7.2)
    save(fig, "wbs.png")


# ---------------------------------------------------------------- Gantt chart
TASKS = [
    # id, name, start, end, owner
    ("1.1–1.2", "Problem study & literature survey", "2026-09-01", "2026-09-12", "All"),
    ("1.3", "Synopsis & Phase-I review", "2026-09-08", "2026-09-15", "Aadil"),
    ("2", "Requirements: stories, story map, SRS", "2026-09-16", "2026-09-30", "Aadil"),
    ("3", "System design (architecture, contract, API, UI)", "2026-10-01", "2026-10-15", "All"),
    ("4.1", "Smart contract & Hardhat tests", "2026-10-16", "2026-10-23", "Anshuman"),
    ("4.2", "Backend API (Express)", "2026-10-16", "2026-10-23", "Rahul"),
    ("4.3", "Frontend (React + MetaMask)", "2026-10-18", "2026-10-23", "Nimit"),
    ("4.4", "Integration & one-command start", "2026-10-22", "2026-10-24", "Aadil"),
    ("5.1", "Time-limited delegation", "2026-10-24", "2026-10-25", "Anshuman"),
    ("5.2–5.3", "Key rotation & versioning", "2026-10-25", "2026-10-26", "Anshuman"),
    ("6", "Testing & bug fixes (expiry fix)", "2026-10-23", "2026-10-28", "All"),
    ("7.1", "Phase-II report", "2026-10-26", "2026-11-05", "Aadil"),
    ("7.2", "Phase-II presentation (PPT)", "2026-10-28", "2026-11-05", "Rahul & Nimit"),
    ("7.3", "SE report (this document)", "2026-11-05", "2026-11-14", "Aadil"),
]
MILESTONES = [  # name, date, label row (-1 above, +1 below), horizontal alignment
    ("M1 Synopsis", "2026-09-15", -1, "right"), ("M2 Repo created", "2026-09-16", 1, "left"),
    ("M3 Core system", "2026-10-23", -1, "right"), ("M4 Novelties", "2026-10-25", 1, "center"),
    ("M5 Phase-II", "2026-10-27", -1, "left"), ("M6 SE report", "2026-11-14", -1, "center"),
]


def gantt():
    fig, ax = plt.subplots(figsize=(10, 5.6))
    colors = {"All": "#9aa7b8", "Aadil": "#7b61c2", "Anshuman": "#2b5fb3", "Rahul": "#2e8b57", "Nimit": "#c27c0e",
              "Rahul & Nimit": "#5f9e6e"}
    d = lambda s: dt.datetime.strptime(s, "%Y-%m-%d")
    for i, (tid, name, s, e, who) in enumerate(TASKS):
        start, end = d(s), d(e) + dt.timedelta(days=1)
        ax.barh(i, (end - start).days, left=start, color=colors[who], height=0.55)
    ax.set_yticks(range(len(TASKS)))
    ax.set_yticklabels([f"{t[0]}  {t[1]}" for t in TASKS], fontsize=8.5)
    ax.invert_yaxis()
    # milestones: diamonds on their own row above the tasks, labels staggered so they never overlap
    for name, day, row, ha in MILESTONES:
        x = d(day)
        ax.axvline(x, color="#b3261e", lw=0.7, ls=(0, (3, 3)), alpha=0.7)
        ax.plot([x], [-1.0], marker="D", color="#b3261e", ms=6)
        ax.text(x, -1.0 + 0.6 * row, name, fontsize=7.5, color="#b3261e",
                ha=ha, va="center", bbox=dict(fc="white", ec="none", pad=0.4))
    ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    plt.setp(ax.get_xticklabels(), fontsize=8, rotation=0)
    ax.grid(True, axis="x", color="#e2e2e2", lw=0.7)
    ax.set_axisbelow(True)
    ax.set_ylim(len(TASKS) - 0.4, -2.0)
    ax.spines[["top", "right"]].set_visible(False)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in colors.values()]
    ax.legend(handles, colors.keys(), loc="lower left", fontsize=8, frameon=False, ncol=5, bbox_to_anchor=(0, -0.16))
    save(fig, "gantt.png")


# ---------------------------------------------------------------- Kanban board
def kanban(stories):
    cols = [("Backlog (R3, proposed)", [s for s in stories if s["status"] == "Proposed"], RED),
            ("In progress", [s for s in stories if s["status"] == "Partial"], AMBER),
            ("Testing", [], BLUE),
            ("Done (R1 + R2)", [s for s in stories if s["status"] == "Implemented"], GREEN)]
    fig, ax = canvas(10, 8.8)
    widths = [24, 17, 9, 45]
    x = 1
    for (title, cards, fc), w in zip(cols, widths):
        ax.add_patch(Rectangle((x, 2), w, 82, fc="#f6f7f9", ec=GREY, lw=1))
        ax.text(x + w / 2, 86, f"{title}  ({len(cards)})", ha="center", fontsize=9.5, fontweight="bold")
        per_col = 2 if w > 30 else 1
        cw = (w - 2 - (per_col - 1)) / per_col
        for k, s in enumerate(cards):
            col, row = k % per_col, k // per_col
            cx, cy = x + 1 + col * (cw + 1), 80 - row * 5.1
            ax.add_patch(FancyBboxPatch((cx, cy - 4.2), cw, 4.2, boxstyle="round,pad=0,rounding_size=0.6", fc=fc, ec=EDGE, lw=0.6))
            ax.text(cx + 0.6, cy - 2.1, f"{s['id']} {s['short']}", fontsize=6.6, va="center")
            ax.text(cx + cw - 0.6, cy - 2.1, f"{s['sp']}", fontsize=6.6, va="center", ha="right", fontweight="bold")
        x += w + 1
    save(fig, "kanban.png")


if __name__ == "__main__":
    import json

    stories = json.load(open(os.path.join(HERE, "stories.json"), encoding="utf8"))
    p2.architecture()
    p2.dfd0()
    p2.dfd1()
    p2.data_model()
    p2.access_flow()
    use_case()
    activities()
    sequences()
    class_diagram()
    states()
    deployment()
    sdlc()
    wbs()
    gantt()
    kanban(stories)
    print(sorted(os.listdir(os.path.join(HERE, "fig"))))
