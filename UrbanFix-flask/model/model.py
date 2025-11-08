import os

# Lazy-load YOLO model to avoid heavy imports (torch/ultralytics) during app
# startup or module import. Call get_model() to obtain the model instance.
HERE = os.path.dirname(__file__)
MODEL_PATH = os.path.join(HERE, 'best.pt')

_MODEL = None

def get_model():
	"""Return a singleton YOLO model instance, loading it on first call."""
	global _MODEL
	if _MODEL is None:
		try:
			from ultralytics import YOLO
		except Exception as e:
			# Re-raise with clearer message for the app developer
			raise ImportError("Failed to import ultralytics. Ensure ultralytics and torch are installed.") from e
		_MODEL = YOLO(MODEL_PATH)
	return _MODEL

# Backwards-compatible alias for existing imports
MODEL = None
