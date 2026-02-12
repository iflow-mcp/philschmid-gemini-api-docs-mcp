#!/usr/bin/env python3
"""测试stdio模式的MCP服务器"""
import asyncio
import json
import sys
import os

async def test_mcp_server():
    """测试MCP服务器"""
    # 移除PORT环境变量以确保使用stdio模式
    env = os.environ.copy()
    env.pop('PORT', None)
    env['GEMINI_DOCS_DB_PATH'] = '/tmp/test_gemini_docs_stdio.db'

    # 启动服务器进程
    proc = await asyncio.create_subprocess_exec(
        '/app/auto-mcp-upload/.venv/bin/python',
        '-m',
        'gemini_docs_mcp.server',
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        env=env
    )

    # 等待服务器启动
    await asyncio.sleep(2)

    # 发送初始化请求
    init_request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {
                "name": "test-client",
                "version": "1.0.0"
            }
        }
    }

    proc.stdin.write(json.dumps(init_request).encode() + b'\n')
    await proc.stdin.drain()

    # 读取响应
    try:
        response = await asyncio.wait_for(proc.stdout.readline(), timeout=10)
        if response:
            print(f"收到响应: {response.decode().strip()}")

            # 发送tools/list请求
            tools_request = {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/list"
            }

            proc.stdin.write(json.dumps(tools_request).encode() + b'\n')
            await proc.stdin.drain()

            # 读取工具列表响应
            tools_response = await asyncio.wait_for(proc.stdout.readline(), timeout=10)
            if tools_response:
                print(f"工具列表响应: {tools_response.decode().strip()}")
                return True
    except asyncio.TimeoutError:
        print("超时")

    # 清理
    proc.terminate()
    await proc.wait()
    return False

if __name__ == '__main__':
    success = asyncio.run(test_mcp_server())
    sys.exit(0 if success else 1)