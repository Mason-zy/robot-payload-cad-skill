#!/usr/bin/env python3
"""Write an agent-neutral MCP stdio config fragment for CAD and MuJoCo tools."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--uv",required=True,help="Absolute path to uv executable")
    p.add_argument("--output",required=True,help="Output JSON config path")
    p.add_argument("--python-version",default="3.12")
    a=p.parse_args()
    uv=str(Path(a.uv).expanduser().resolve())
    if not Path(uv).exists():
        raise SystemExit(f"uv executable not found: {uv}")
    version=a.python_version
    data={
      "mcpServers":{
        "build123d-mcp":{
          "command":uv,
          "args":["tool","run","--python",version,"build123d-mcp@latest"]
        },
        "mujoco-mcp":{
          "command":uv,
          "args":[
            "tool","run","--python",version,
            "--with","mcp<2",
            "--from","git+https://github.com/Rongxuan-Zhou/mujoco-mcp-server",
            "mujoco-mcp"
          ],
          "env":{"MUJOCO_MCP_NO_RENDER":"1"}
        }
      }
    }
    out=Path(a.output).expanduser().resolve()
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(data,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"config":str(out),"servers":list(data["mcpServers"].keys())},indent=2))
if __name__=="__main__":
    main()
