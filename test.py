import mediapipe as mp

print("File:", mp.__file__)
print("Version:", getattr(mp, "__version__", "No version"))
print("Has solutions:", hasattr(mp, "solutions"))