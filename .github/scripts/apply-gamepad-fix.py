#!/usr/bin/env python3
from pathlib import Path
import sys

target = Path(sys.argv[1])
if not target.is_file():
    raise SystemExit(f"Gamepad HTML not found: {target}")

content = target.read_text(encoding="utf-8")
old = """  #faces{position:relative;width:min(40vh,26vw);height:min(40vh,26vw)}
  #faces .btn{position:absolute;width:34%;height:34%;border-radius:50%;font-size:4.2vh}
  .triangle{left:33%;top:0;color:#3ddc97}.cross{left:33%;bottom:0;color:#4da3ff}.square{left:0;top:33%;color:#ff7ad9}.circle{right:0;top:33%;color:#ff5c5c}"""
new = """  #faces{position:relative;width:min(48vh,30vw);height:min(48vh,30vw);transform:translateY(6vh)}
  /* Action buttons enlarged by about 20%, with comfortable spacing. */
  #faces .btn{position:absolute;width:34%;height:34%;border-radius:50%;font-size:4.8vh}
  .triangle{left:33%;top:0;color:#3ddc97}.cross{left:33%;bottom:0;color:#4da3ff}.square{left:0;top:33%;color:#ff7ad9}.circle{right:0;top:33%;color:#ff5c5c}
  @media (max-height:600px){#faces{width:min(48vh,30vw);height:min(48vh,30vw);transform:translateY(4vh)}#faces .btn{font-size:4.6vh}}"""

if new in content:
    print("Gamepad fix already applied.")
elif old in content:
    target.write_text(content.replace(old, new, 1), encoding="utf-8")
    print("Gamepad buttons enlarged and moved down.")
else:
    raise SystemExit("Expected original Gamepad CSS was not found; refusing to alter an unknown layout.")
