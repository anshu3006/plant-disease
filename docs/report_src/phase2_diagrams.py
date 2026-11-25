"""Draws every figure for the report into ./fig as PNG (300 dpi)."""
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Ellipse, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "fig")
os.makedirs(OUT, exist_ok=True)

plt.rcParams["font.family"] = "Times New Roman"
plt.rcParams["font.size"] = 11

INK = "#1a1a1a"
EDGE = "#333333"
GREY = "#666666"
BLUE = "#dbe7f7"
GREEN = "#dff1e2"
AMBER = "#fbedd0"
VIOLET = "#ebe3f7"
PLAIN = "#ffffff"
ACCENT = "#2b5fb3"


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w * 10)
    ax.set_ylim(0, h * 10)
    ax.axis("off")
    return fig, ax


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=300, bbox_inches="tight", pad_inches=0.08, facecolor="white")
    plt.close(fig)


def box(ax, x, y, w, h, title, lines=(), fc=PLAIN, ec=EDGE, fs=11, lw=1.2, title_fs=None, round_=True):
    """x, y = bottom-left."""
    style = "round,pad=0,rounding_size=1.2" if round_ else "square,pad=0"
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=style, fc=fc, ec=ec, lw=lw))
    n = len(lines)
    tfs = title_fs or fs + 0.5
    if n == 0:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=tfs, fontweight="bold", color=INK)
        return
    # centre the title + lines block vertically
    g = fs * 0.28
    span = g * 1.15 + (n - 1) * g
    title_y = y + h / 2 + span / 2
    ax.text(x + w / 2, title_y, title, ha="center", va="center", fontsize=tfs, fontweight="bold", color=INK)
    for i, line in enumerate(lines):
        ax.text(x + w / 2, title_y - g * 1.15 - i * g, line, ha="center", va="center", fontsize=fs - 1, color=INK)


def container(ax, x, y, w, h, label, fc="#f7f7f7"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.5", fc=fc, ec=GREY, lw=1, ls=(0, (4, 3))))
    ax.text(x + 1.5, y + h - 2.2, label, ha="left", va="center", fontsize=10.5, fontstyle="italic", color=GREY)


def arrow(ax, p1, p2, label=None, both=False, ls="-", color=EDGE, lw=1.2, label_pos=0.5, dx=0, dy=1.6, fs=9.5, rad=0.0, ha="center"):
    style = "<|-|>" if both else "-|>"
    ax.add_patch(
        FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=11, color=color, lw=lw, ls=ls,
                        connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0)
    )
    if label:
        mx = p1[0] + (p2[0] - p1[0]) * label_pos + dx
        my = p1[1] + (p2[1] - p1[1]) * label_pos + dy
        ax.text(mx, my, label, ha=ha, va="center", fontsize=fs, color=INK,
                bbox=dict(fc="white", ec="none", pad=0.6))


def polyline(ax, pts, label=None, label_at=None, ls="-", fs=9.5):
    xs, ys = zip(*pts)
    ax.plot(xs[:-1] + (xs[-1],), ys[:-1] + (ys[-1],), color=EDGE, lw=1.2, ls=ls, solid_capstyle="butt")
    arrow(ax, pts[-2], pts[-1], ls=ls)
    if label:
        ax.text(*label_at, label, ha="center", va="center", fontsize=fs, color=INK, bbox=dict(fc="white", ec="none", pad=0.6))


# ---------------------------------------------------------------- 5.1 architecture
def architecture():
    fig, ax = canvas(10, 8.2)
    ax.set_ylim(5, 82)
    container(ax, 2, 61, 96, 19, "Client layer (user's browser)", fc="#f4f7fc")
    box(ax, 6, 63.5, 40, 12, "Frontend (React + Vite)", ["Dashboard, Upload, My Files, Shared,", "Delegated, Audit Log, Admin pages"], fc=BLUE)
    box(ax, 56, 63.5, 38, 12, "MetaMask wallet", ["Holds the private key", "Signs login, confirms transactions"], fc=BLUE)
    arrow(ax, (46, 69.5), (56, 69.5), both=True)
    ax.text(51, 72.6, "sign", ha="center", fontsize=9.5)

    container(ax, 2, 25, 52, 31, "Application layer (Node.js + Express)", fc="#f4faf5")
    box(ax, 5, 43, 22, 9, "Auth controller", ["nonce, signature, JWT"], fc=GREEN, fs=10)
    box(ax, 29, 43, 22, 9, "File / Version ctrl", ["upload, download, rotate"], fc=GREEN, fs=10)
    box(ax, 5, 28, 14, 10, "Encryption", ["AES-256-GCM", "SHA-256"], fc=PLAIN, fs=9.5)
    box(ax, 21, 28, 14, 10, "Key manager", ["keys wrapped", "with MASTER_KEY"], fc=PLAIN, fs=9.5)
    box(ax, 37, 28, 14, 10, "IPFS / Chain", ["service", "clients"], fc=PLAIN, fs=9.5)
    arrow(ax, (40, 43), (40, 38))
    arrow(ax, (16, 43), (12, 38))
    arrow(ax, (35, 43), (28, 38))

    container(ax, 60, 25, 38, 31, "Trust & storage layer", fc="#fdf8ee")
    box(ax, 63, 41, 32, 11.5, "FileStorage smart contract", ["users, files, policies, grants,", "delegations, versions, events"], fc=AMBER, fs=10)
    box(ax, 63, 28, 32, 9.5, "IPFS (Kubo / local store)", ["encrypted files by CID"], fc=AMBER, fs=10)

    ax.text(5, 20.5, "Data off the browser:", fontsize=9.5, color=GREY, fontstyle="italic")
    ax.text(5, 16.5, "• the plain file never reaches IPFS; only AES-256 ciphertext is stored there", fontsize=9.5, color=INK)
    ax.text(5, 12.8, "• the blockchain stores only the CID, SHA-256 hash, policy and audit events", fontsize=9.5, color=INK)
    ax.text(5, 9.1, "• the backend releases a file only when canAccess() on the contract returns true", fontsize=9.5, color=INK)

    arrow(ax, (20, 63.5), (20, 52), label="REST API + JWT", dx=9, dy=0)
    arrow(ax, (79, 63.5), (79, 52.5), label="transactions", dx=7.5, dy=0)
    arrow(ax, (51, 47.5), (63, 47.5), label="canAccess", dy=2.4, fs=9)
    arrow(ax, (51, 33), (63, 33), both=True, label="ciphertext", dy=2.4, fs=9)
    save(fig, "fig_architecture.png")


# ---------------------------------------------------------------- 5.2 DFD level 0
def dfd0():
    fig, ax = canvas(10, 6.4)
    ax.add_patch(Ellipse((50, 32), 26, 22, fc=BLUE, ec=EDGE, lw=1.3))
    ax.text(50, 36, "0.0", ha="center", fontsize=11, fontweight="bold")
    ax.text(50, 31, "IPFS Blockchain\nFile Sharing\nSystem", ha="center", va="center", fontsize=11.5, fontweight="bold")

    def ent(x, y, t):
        ax.add_patch(Rectangle((x, y), 16, 8, fc=PLAIN, ec=EDGE, lw=1.3))
        ax.text(x + 8, y + 4, t, ha="center", va="center", fontsize=11, fontweight="bold")

    ent(2, 54, "Admin")
    ent(2, 28, "File Owner")
    ent(82, 28, "Requester")
    ent(82, 4, "Delegate")
    arrow(ax, (18, 58), (41, 40.5), label="user attributes", label_pos=0.45, dx=3, dy=2.5)
    arrow(ax, (18, 34), (37, 34), label="file, policy, grant/revoke,\nrotate, new version", dy=4)
    arrow(ax, (37, 29.5), (18, 29.5), label="CID, versions,\naudit log", dy=-4.4)
    arrow(ax, (82, 34), (63, 34), label="wallet signature,\nfile request", dy=4)
    arrow(ax, (63, 29.5), (82, 29.5), label="file or\nACCESS DENIED", dy=-4.4)
    arrow(ax, (82, 9), (58, 22.5), label="grant / revoke\n(time-limited)", label_pos=0.45, dx=-4, dy=-4)
    save(fig, "fig_dfd0.png")


# ---------------------------------------------------------------- 5.3 DFD level 1
def dfd1():
    fig, ax = canvas(10, 9.8)

    def proc(cx, cy, num, name):
        ax.add_patch(Ellipse((cx, cy), 22, 11.5, fc=BLUE, ec=EDGE, lw=1.2))
        ax.text(cx, cy + 2.2, num, ha="center", va="center", fontsize=10, fontweight="bold")
        ax.text(cx, cy - 1.5, name, ha="center", va="center", fontsize=10)

    def store(x, y, w, label):
        ax.plot([x, x + w], [y + 6, y + 6], color=EDGE, lw=1.3)
        ax.plot([x, x + w], [y, y], color=EDGE, lw=1.3)
        ax.plot([x, x], [y, y + 6], color=EDGE, lw=1.3)
        ax.text(x + w / 2 + 1, y + 3, label, ha="center", va="center", fontsize=10.5)

    def ent(x, y, t):
        ax.add_patch(Rectangle((x, y), 15, 7, fc=PLAIN, ec=EDGE, lw=1.3))
        ax.text(x + 7.5, y + 3.5, t, ha="center", va="center", fontsize=10.5, fontweight="bold")

    # entities and processes on top, IPFS + key store in the centre, the ledger as a wide store at the bottom
    ent(2, 81.5, "User")
    ent(83, 81.5, "Admin")
    proc(32, 85, "1.0", "Authenticate wallet")
    proc(66, 85, "2.0", "Register attributes")
    proc(17, 62, "3.0", "Encrypt & store\n(upload, rotate)")
    proc(20, 34, "6.0", "Manage access,\ndelegate")
    proc(84, 62, "5.0", "Download & verify")
    proc(84, 34, "4.0", "Decide access\n(ABAC)")
    store(38, 64, 24, "D2  IPFS (ciphertext)")
    store(38, 50, 24, "D3  Key store")
    store(2, 3, 96, "D1  Blockchain ledger (users, files, policies, grants, delegations, versions, events)")

    arrow(ax, (17, 85), (21, 85))
    arrow(ax, (83, 85), (77, 85))
    arrow(ax, (27, 79.6), (21, 67.6), label="JWT", dx=-3.5)
    # 2.0 -> D1 around the right margin
    ax.plot([66, 66, 99.5, 99.5], [90.75, 95, 95, 6], color=EDGE, lw=1.2)
    arrow(ax, (99.5, 6), (98, 6))
    ax.text(97.5, 70, "attributes", rotation=90, ha="center", va="center", fontsize=9.5,
            bbox=dict(fc="white", ec="none", pad=0.4))
    arrow(ax, (27.5, 64), (38, 66.5), label="ciphertext", dy=2.3)
    arrow(ax, (26.5, 59), (38, 53.5), label="file key", dy=-2.6)
    arrow(ax, (7, 59.4), (7, 9))
    ax.text(5.2, 46, "CID, hash, policy, version", rotation=90, ha="center", va="center", fontsize=9,
            bbox=dict(fc="white", ec="none", pad=0.4))
    arrow(ax, (20, 28.3), (20, 9), label="grants, delegations", label_pos=0.55, fs=9)
    arrow(ax, (62, 67), (73, 63.5), label="ciphertext", dy=2.2)
    arrow(ax, (62, 53), (73.5, 59.5), label="key", dy=-2)
    arrow(ax, (84, 9), (84, 28.3), label="policy, attributes, grants", label_pos=0.45, fs=9)
    arrow(ax, (84, 39.8), (84, 56.3), label="allow / deny", dx=0)
    save(fig, "fig_dfd1.png")


# ---------------------------------------------------------------- sequence diagram helper
def sequence(name, actors, messages, height, width=10, notes=()):
    fig, ax = canvas(width, height)
    W = width * 10
    top = height * 10 - 4
    n = len(actors)
    xs = [W * (i + 0.5) / n for i in range(n)]
    for x, a in zip(xs, actors):
        ax.add_patch(FancyBboxPatch((x - 9, top - 6), 18, 6, boxstyle="round,pad=0,rounding_size=1", fc=BLUE, ec=EDGE, lw=1.2))
        ax.text(x, top - 3, a, ha="center", va="center", fontsize=10.5, fontweight="bold")
        ax.plot([x, x], [top - 6, 2], color=GREY, lw=1, ls=(0, (4, 3)))
    y = top - 11
    for m in messages:
        if m[0] == "note":
            _, i, text = m
            ax.text(xs[i] + 1.5, y + 0.5, text, ha="left", va="center", fontsize=9, color=GREY, fontstyle="italic",
                    bbox=dict(fc="#fffbe9", ec="#d9c98a", lw=0.8, pad=1.5))
            y -= 6
            continue
        a, b, text = m[:3]
        dashed = len(m) > 3 and m[3] == "reply"
        if a == b:
            x = xs[a]
            ax.add_patch(FancyArrowPatch((x, y + 1.2), (x, y - 2.3), arrowstyle="-|>", mutation_scale=10, color=EDGE, lw=1.1,
                                         connectionstyle="arc3,rad=-1.6"))
            ax.text(x + 4.5, y - 0.6, text, ha="left", va="center", fontsize=9.3)
            y -= 7
            continue
        arrow(ax, (xs[a], y), (xs[b], y), ls=(0, (4, 2)) if dashed else "-", lw=1.1)
        ax.text((xs[a] + xs[b]) / 2, y + 1.7, text, ha="center", va="center", fontsize=9.3,
                bbox=dict(fc="white", ec="none", pad=0.3))
        y -= 6.3
    save(fig, name)


def seq_login():
    sequence(
        "fig_seq_login.png",
        ["User / Frontend", "MetaMask", "Backend", "Smart contract"],
        [
            (0, 1, "eth_requestAccounts"),
            (1, 0, "wallet address", "reply"),
            (0, 2, "GET /auth/nonce/:address"),
            (2, 2, "create message + random nonce (5 min)"),
            (2, 0, "message to sign", "reply"),
            (0, 1, "personal_sign(message)"),
            (1, 0, "ECDSA signature", "reply"),
            (0, 2, "POST /auth/verify {address, signature}"),
            (2, 2, "recover signer; delete nonce"),
            (2, 3, "getUser(address), admin()"),
            (3, 2, "attributes, admin flag", "reply"),
            (2, 0, "JWT (HMAC-SHA256, 8 h) + profile", "reply"),
        ],
        height=8.6,
    )


def seq_upload():
    sequence(
        "fig_seq_upload.png",
        ["User / Frontend", "Backend", "IPFS", "Smart contract"],
        [
            (0, 1, "POST /files/upload (file, JWT)"),
            (1, 3, "getUser(): registered?"),
            (3, 1, "yes", "reply"),
            (1, 1, "hash = SHA-256(file); key = random 256-bit"),
            (1, 1, "cipher = AES-256-GCM(file, key)"),
            (1, 2, "add(cipher)"),
            (2, 1, "CID", "reply"),
            (1, 1, "store key wrapped with MASTER_KEY"),
            (1, 0, "CID, hash", "reply"),
            (0, 3, "uploadFile(CID, name, hash, policy) via MetaMask"),
            (3, 3, "store file + version 1; emit events"),
            (3, 0, "fileId", "reply"),
        ],
        height=8.8,
    )


def seq_rotation():
    sequence(
        "fig_seq_rotation.png",
        ["Owner / Frontend", "Backend", "IPFS", "Smart contract"],
        [
            ("note", 0, "Phase 1: prepare"),
            (0, 1, "POST /rotate/prepare {reason}"),
            (1, 3, "owner or active delegate?"),
            (1, 2, "cat(oldCID)"),
            (2, 1, "old ciphertext", "reply"),
            (1, 1, "decrypt (old key); encrypt (new key)"),
            (1, 2, "add(new ciphertext)"),
            (2, 1, "newCID", "reply"),
            (1, 0, "oldCID, newCID (old key still kept)", "reply"),
            ("note", 0, "Phase 2: record on-chain"),
            (0, 3, "rotateKey / revokeAndRotate (MetaMask)"),
            (3, 3, "append version; emit KeyRotated"),
            ("note", 0, "Phase 3: crypto-shred"),
            (0, 1, "POST /rotate/commit {oldCID}"),
            (1, 3, "getVersions(): oldCID rotated?"),
            (1, 1, "delete old key"),
            (1, 2, "unpin(oldCID)"),
        ],
        height=12.2,
    )


# ---------------------------------------------------------------- 5.6 access decision flowchart
def access_flow():
    fig, ax = canvas(10, 9.2)

    def dec(cx, cy, text):
        w, h = 26, 9
        ax.add_patch(plt.Polygon([(cx - w / 2, cy), (cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2)], fc=AMBER, ec=EDGE, lw=1.2))
        ax.text(cx, cy, text, ha="center", va="center", fontsize=10)

    def res(cx, cy, text, ok):
        box(ax, cx - 9, cy - 3.2, 18, 6.4, text, fc="#dff1e2" if ok else "#f9dcd9", fs=10, title_fs=10.5)

    cx = 38
    box(ax, cx - 14, 84, 28, 6.5, "canAccess(file, user)", fc=BLUE)
    ys = [74, 62, 50, 38, 26, 14]
    texts = ["user is owner?", "file inactive?", "user revoked?", "active grant?\n(not expired, maker active)", "user registered?", "all policy fields\nmatch attributes?"]
    yes_ok = [True, False, False, True, None, True]
    arrow(ax, (cx, 84), (cx, ys[0] + 4.5))
    for i, (y, t) in enumerate(zip(ys, texts)):
        dec(cx, y, t)
        if i < len(ys) - 1:
            arrow(ax, (cx, y - 4.5), (cx, ys[i + 1] + 4.5), label="no" if i != 4 else "yes", dx=3, dy=0)
    # side branches: "yes" for every check except "registered?", where "no" leads to DENY
    for i, y in enumerate(ys):
        if i == 4:
            res(80, y, "DENY", False)
            arrow(ax, (cx + 13, y), (71, y), label="no", dy=1.8)
            continue
        ok = yes_ok[i]
        res(80, y, "ALLOW" if ok else "DENY", ok)
        arrow(ax, (cx + 13, y), (71, y), label="yes", dy=1.8)
    arrow(ax, (cx, ys[5] - 4.5), (cx, 7.7), label="no", dx=3, dy=0)
    res(cx, 4.5, "DENY", False)
    save(fig, "fig_access_flow.png")


# ---------------------------------------------------------------- 5.8 delegation timeline
def delegation():
    fig, ax = canvas(10, 5.0)
    ax.plot([8, 95], [30, 30], color=EDGE, lw=1.3)
    for x, t in [(10, "Day 0"), (35, "Day 2"), (60, "Day 5"), (91.5, "Day 7")]:
        ax.plot([x if t != "Day 7" else 88] * 2, [29, 31], color=EDGE, lw=1.2)
        ax.text(x, 26.5, t, ha="center", fontsize=9.5, color=GREY)
    ax.add_patch(Rectangle((10, 34), 78, 5, fc=AMBER, ec=EDGE, lw=1))
    ax.text(49, 36.5, "Delegation: TA may grant / revoke for file #1 (expires Day 7)", ha="center", va="center", fontsize=10)
    ax.add_patch(Rectangle((35, 15), 53, 5, fc=GREEN, ec=EDGE, lw=1))
    ax.text(61.5, 17.5, "Grant to Student B (requested 30 days, capped at Day 7)", ha="center", va="center", fontsize=10)
    ax.add_patch(Rectangle((60, 7), 10, 5, fc=GREEN, ec=EDGE, lw=1))
    ax.text(65, 9.5, "1 h grant", ha="center", va="center", fontsize=9.5)
    ax.plot([88, 88], [5, 41], color="#b3261e", lw=1.4, ls=(0, (4, 3)))
    ax.text(87, 43, "delegation ends: every grant the TA made ends too", fontsize=9.5, color="#b3261e", ha="right")
    ax.text(10, 47.5, "Owner (Faculty)  →  delegateManagement(file #1, TA, Day 7)", fontsize=10.5, fontweight="bold")
    save(fig, "fig_delegation.png")


# ---------------------------------------------------------------- 5.9 data model
def data_model():
    fig, ax = canvas(10, 7.4)

    def ent(x, y, w, title, fields, fc):
        h = 7.2 + 3.1 * len(fields)
        ax.add_patch(Rectangle((x, y - h), w, h, fc=PLAIN, ec=EDGE, lw=1.2))
        ax.add_patch(Rectangle((x, y - 4.6), w, 4.6, fc=fc, ec=EDGE, lw=1.2))
        ax.text(x + w / 2, y - 2.3, title, ha="center", va="center", fontsize=11, fontweight="bold")
        for i, f in enumerate(fields):
            ax.text(x + 1.2, y - 7 - i * 3.1, f, ha="left", va="center", fontsize=9.5, family="Consolas")
        return y - h  # bottom edge

    ent(1, 72, 26, "User", ["address (key)", "role : string", "department : string", "organization : string", "registered : bool"], BLUE)
    file_bottom = ent(36, 72, 28, "File", ["id : uint256 (key)", "owner : address", "cid : string", "name : string", "contentHash : bytes32", "policy : Policy", "active : bool", "uploadedAt : uint256", "version : uint32"], AMBER)
    ent(73, 72, 26, "Policy", ["role : string", "department : string", "organization : string", "(empty = any)"], AMBER)
    ent(36, 28, 28, "Version", ["cid : string", "contentHash : bytes32", "reason : enum", "by : address", "createdAt : uint64"], VIOLET)
    ent(1, 28, 26, "Grant (file, user)", ["grantExpiry : uint64", "grantedBy : address", "revoked : bool", "revokedBy : address"], GREEN)
    ent(73, 28, 26, "Delegation", ["(file, delegate)", "delegationExpiry : uint64"], GREEN)
    arrow(ax, (27, 62), (36, 62), label="owns", dy=2.4, fs=9)
    ax.text(31.5, 59.2, "1 : N", ha="center", fontsize=9)
    arrow(ax, (64, 62), (73, 62), label="has", dy=2.4, fs=9)
    ax.text(68.5, 59.2, "1 : 1", ha="center", fontsize=9)
    arrow(ax, (50, file_bottom), (50, 28), label="history  1 : N", dx=8, dy=0, fs=9)
    arrow(ax, (38, file_bottom), (20, 28), label="1 : N", label_pos=0.5, dx=-3, dy=0, fs=9)
    arrow(ax, (62, file_bottom), (80, 28), label="1 : N", label_pos=0.5, dx=3, dy=0, fs=9)
    save(fig, "fig_data_model.png")


# ---------------------------------------------------------------- results charts
def charts():
    gas = json.load(open(os.path.join(HERE, "gas.json")))
    perf = json.load(open(os.path.join(HERE, "perf.json")))

    rows = [g for g in gas if g["name"] != "Deploy contract"]
    rows.sort(key=lambda g: g["gas"])
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    names = [g["name"] for g in rows]
    vals = [g["gas"] / 1000 for g in rows]
    colors = [ACCENT if n in ("delegateManagement", "rotateKey", "revokeAndRotate", "addVersion", "revokeDelegation", "grantTemporaryAccess") else "#9aa7b8" for n in names]
    bars = ax.barh(names, vals, color=colors)
    for b, v in zip(bars, vals):
        ax.text(v + 6, b.get_y() + b.get_height() / 2, f"{v:,.1f}k", va="center", fontsize=9)
    ax.set_xlabel("Gas used (thousands)")
    ax.set_xlim(0, max(vals) * 1.15)
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(axis="y", labelsize=9.5)
    ax.text(0.99, 0.04, "blue = novelty functions", transform=ax.transAxes, ha="right", fontsize=9, color=ACCENT)
    save(fig, "fig_gas.png")

    c = perf["crypto"]
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    sizes = [r["size"] / (1024 * 1024) for r in c]
    for key, label, style in [("encryptMs", "AES-256-GCM encrypt", "o-"), ("decryptMs", "AES-256-GCM decrypt", "s-"), ("sha256Ms", "SHA-256 hash", "^-")]:
        ax.plot(sizes, [r[key] for r in c], style, label=label, lw=1.4, ms=5)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks(sizes)
    ax.set_xticklabels([r["label"] for r in c])
    ax.set_xlabel("File size")
    ax.set_ylabel("Time (ms, median of 5 runs)")
    ax.grid(True, which="major", color="#dddddd", lw=0.7)
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    save(fig, "fig_crypto_time.png")

    api = perf["api"]["rows"]
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    import numpy as np

    x = np.arange(len(api))
    w = 0.2
    series = [("uploadMs", "Encrypt + IPFS upload"), ("chainMs", "On-chain uploadFile tx"), ("downloadMs", "Check + decrypt + download"), ("rotateMs", "Full key rotation")]
    for i, (k, label) in enumerate(series):
        ax.bar(x + (i - 1.5) * w, [r[k] for r in api], w, label=label)
    ax.set_xticks(x)
    ax.set_xticklabels([r["label"] for r in api])
    ax.set_xlabel("File size")
    ax.set_ylabel("Time (ms, median of 3 runs)")
    ax.legend(frameon=False, fontsize=9)
    ax.grid(True, axis="y", color="#dddddd", lw=0.7)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    save(fig, "fig_latency.png")


if __name__ == "__main__":
    architecture()
    dfd0()
    dfd1()
    seq_login()
    seq_upload()
    seq_rotation()
    access_flow()
    delegation()
    data_model()
    charts()
    print("figures:", sorted(os.listdir(OUT)))
