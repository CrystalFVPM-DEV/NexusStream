# NexusStream 🚀
**Universal Asset Distribution & Notification Engine**

NexusStream is a lightweight, high-performance orchestrator designed to manage and distribute assets (files) across different platforms while providing real-time notifications.

---

## 🌟 Features
- **Modular Notifier:** Integrated Mumble/Voice support (extensible to Discord/Webhooks).
- **Asset Watcher:** Ultra-efficient real-time monitoring of the `/public` directory.
- **Admin Portal:** Secure management dashboard with Drag & Drop uploads and Dark Mode.
- **Agnostic API:** Simple JSON endpoints for integration with games (Minecraft, etc.) or web apps.
- **Docker Ready:** Optimized for production with automated security and resource management.

---

## 🛠 Quick Start

1. **Configure Environment:**
   Edit `.env` with your settings (Mumble, etc. - Optional).

2. **Deploy with Docker:**
   ```bash
   docker compose up --build -d
   ```

3. **Retrieve Credentials:**
   Check the logs for the auto-generated admin password:
   ```bash
   docker logs nexusstream
   ```

4. **Access Dashboard:**
   Open `http://your-vps-ip:8000`

---

## ⚙️Tips and Recommendations

**🔒 Production & SSL (Let's Encrypt)**
For production environments, it is highly recommended to secure NexusStream using a Reverse Proxy (such as Nginx Proxy Manager, Traefik, or Caddy).
 * Domain Setup: Point your domain A record (e.g., assets.yourdomain.com) to your VPS IP.
 * SSL Termination: Use your proxy to handle the SSL handshake via Let's Encrypt.
 * Internal Routing: Forward incoming HTTPS traffic from your proxy to internal port 8000.
   > Note: Enabling SSL is crucial for the security of your Admin Portal and JWT session tokens.
   > 
**📡 API & System Integration**
NexusStream is built to act as a "Headless Asset Engine." You can consume its data from any external game server or web application using simple HTTP requests.
Endpoint: GET /api/latest
Description: Returns a JSON list of the most recent assets uploaded to the system.
Example Request:
`curl -X GET "http://your-vps-ip:8000/api/latest?limit=5"`

**Common Use Cases:**
 * Minecraft: Automate resource pack distribution by fetching the latest download URL.
 * FiveM: Dynamically sync server-side assets, maps, or scripts.
 * Custom Apps: Display a "Latest Downloads" feed on your community website.

**💡 Pro Tips**
 * Custom Directories: If your server stores files in non-standard directories (like /var/www/assets), you can simply mount those paths as Docker volumes. NexusStream will monitor them in real-time as if they were local.
 * Security First: After your first successful login, remember to update your JWT_SECRET_KEY in the .env file to ensure your admin sessions are fully encrypted with a unique key.
 * Performance: The Asset Watcher uses native system events (inotify). This ensures zero-latency notifications with nearly 0% CPU overhead, even when monitoring large directories.

---

## 📄 License
Distributed under the MIT License.
