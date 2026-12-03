            return redirect(url_for("home"))

        return render_template("login.html", error="Login fehlgeschlagen.")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
def home():
    if not require_login():
        return redirect(url_for("login"))

    return render_template(
        "index1.html",
        username=session["username"],
        participant_id=get_participant_id()
    )


@app.route("/load_chat", methods=["GET"])
def load_chat():
    if not require_login():
        return jsonify({"error": "Nicht eingeloggt"}), 401

    try:
        chat_history = load_chat_history_from_seafile()
        return jsonify({"chat_history": chat_history})
    except Exception as e:
        return jsonify({"error": f"Fehler beim Laden: {str(e)}"}), 500


@app.route("/send", methods=["POST"])
def send():
    if not require_login():
        return jsonify({"error": "Nicht eingeloggt"}), 401

    data = request.get_json(silent=True) or {}
    user_message = data.get("message", "")
    if not isinstance(user_message, str):
        return jsonify({"error": "Ungültige Nachricht"}), 400
    user_message = user_message.strip()

    if not user_message:
        return jsonify({"error": "Leere Nachricht"}), 400

    try:
        chat_history = load_chat_history_from_seafile()

        if not chat_history:
            chat_history.append({
                "role": "assistant",
                "content": "Hallo, ich bin PoliBot, ein politischer Chatbot zum Thema Schuldenbremse. Hast du schon einmal von der Schuldenbremse gehört, und wie stehst du dazu?"
            })

        model_history = chat_history.copy()
        model_history.append({
            "role": "user",
            "content": user_message
        })

        reply = ask_llm(model_history)

        # Nur anonymisierte Inhalte speichern
        chat_history.append({
            "role": "user",
            "content": anonymize_text(user_message)
        })

        chat_history.append({
            "role": "assistant",
            "content": anonymize_text(reply)
        })

        save_chat_history_to_seafile(chat_history)

        return jsonify({"reply": reply})
    except Exception as e:
        print("Fehler bei Chatverarbeitung:", type(e).__name__)
        return jsonify({"error": "Nachricht konnte nicht verarbeitet oder gespeichert werden."}), 500










@app.route("/healthz")
def healthz():
    return "ok", 200



 

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
