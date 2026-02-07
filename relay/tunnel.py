"""Helpers and documentation for exposing the relay to the internet.

The Mac relay runs on your local network. To reach it from your Android phone
when away from home, you need a tunnel or VPN.

Recommended options (pick one):

1. **Tailscale** (easiest, recommended)
   - Install Tailscale on both the Mac and Android phone.
   - They join the same private network automatically.
   - Point the Android client at your Mac's Tailscale IP (e.g. 100.x.y.z:8765).
   - No port forwarding, no public exposure.  TLS via Tailscale's MagicDNS.
   - Setup: https://tailscale.com/download

2. **Cloudflare Tunnel** (if you want a public hostname)
   - Install cloudflared on the Mac.
   - Run: cloudflared tunnel --url http://localhost:8765
   - Gives you a *.trycloudflare.com URL with automatic TLS.
   - For a persistent tunnel, create a named tunnel in the Cloudflare dashboard.
   - Setup: https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/

3. **WireGuard / Other VPN**
   - Any VPN that puts both devices on the same network works.
   - Point the client at the Mac's VPN IP.

Important: If you expose the relay over the public internet, ensure TLS is
terminated by the tunnel provider (both options above handle this). Never
run the relay on a public IP without TLS.
"""
