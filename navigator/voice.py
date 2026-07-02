try:
    import pyttsx3
except ImportError:
    pyttsx3 = None


def speak_navigation(path):
    if not pyttsx3 or not path:
        return False

    text = "Your navigation path is "
    text += " then ".join(path)

    try:
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()
    except Exception:
        return False

    return True