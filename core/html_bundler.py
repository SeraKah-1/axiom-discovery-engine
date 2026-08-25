"""
Standalone HTML Dashboard Bundler.
Merges the condensed visual proof graph and cognitive digest into
a single-file, 100% offline, zero-CDN HTML5 canvas dashboard.
"""
import os
import json
from typing import List, Dict, Any, Optional

class StandaloneHTMLBundler:
    """Embeds discovery datasets directly into timelapse_viewer.html."""

    @staticmethod
    def bundle_dashboard(
        condensed_events: List[Dict[str, Any]],
        digest_data: Optional[Dict[str, Any]] = None,
        template_path: Optional[str] = None,
        output_path: str = "./output/dashboard.html"
    ) -> str:
        """Generates self-contained dashboard.html."""
        if template_path is None or not os.path.exists(template_path):
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            template_path = os.path.join(base_dir, "visualization", "timelapse_viewer.html")

        if not os.path.exists(template_path):
            # Minimal embedded template fallback
            html_template = "<html><head><title>Axiom Discovery Dashboard</title></head><body><h1>Discovery Dashboard</h1></body></html>"
        else:
            with open(template_path, "r", encoding="utf-8") as f:
                html_template = f.read()

        events_json_str = json.dumps(condensed_events, ensure_ascii=False).replace("</script>", "<\\/script>")
        digest_json_str = json.dumps(digest_data or {}, ensure_ascii=False).replace("</script>", "<\\/script>")

        # Injected bootstrap script
        injection_script = f"""
    <!-- EMBEDDED ZERO-DOWNLOAD DATASET -->
    <script id="injected-discovery-dataset">
      window.EMBEDDED_PROOF_EVENTS = {events_json_str};
      window.EMBEDDED_COGNITIVE_DIGEST = {digest_json_str};

      window.addEventListener('DOMContentLoaded', () => {{
        if (window.EMBEDDED_PROOF_EVENTS && window.EMBEDDED_PROOF_EVENTS.length > 0) {{
          console.log("⚡ Auto-loading Embedded Discovery Events:", window.EMBEDDED_PROOF_EVENTS.length);
          if (typeof ingestEvents === 'function') {{
            ingestEvents(window.EMBEDDED_PROOF_EVENTS);
          }}
        }}
      }});
    </script>
        """

        if "</body>" in html_template:
            final_html = html_template.replace("</body>", f"{injection_script}\n</body>")
        else:
            final_html = html_template + f"\n{injection_script}"

        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(final_html)

        file_size_kb = os.path.getsize(output_path) / 1024.0
        print(f"📦 Standalone Dashboard generated: {output_path} ({file_size_kb:.1f} KB)")
        return output_path
