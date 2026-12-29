@echo off
title PostChi PRO Bot Launcher
echo PostChi PRO Bot va Cloudflare Tunnel ishga tushirilmoqda...
start "Cloudflare Tunnel (post.smart-tools.uk)" cmd /c "%~dp0run_tunnel.bat"
start "PostChi PRO Bot" cmd /c "%~dp0run.bat"
