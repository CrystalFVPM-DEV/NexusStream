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

## 📄 License
Distributed under the MIT License.
