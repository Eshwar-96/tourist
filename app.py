        result.style.display = 'block';
      } finally {
        loading.style.display = 'none';
        button.disabled = false;
        button.textContent = 'Explore with AI  →';
      }
    }

    document.getElementById('question').addEventListener('keydown', function(event) {
      if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') askAI();
    });
  </script>
</body>
</html>"""

    return HTMLResponse(page.replace("__OPTIONS__", options))


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "Indian Tourism AI Agent",
        "version": "3.0"
    }


# ============================================================
# START SERVER
# ============================================================

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
