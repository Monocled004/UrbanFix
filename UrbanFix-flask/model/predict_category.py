from .model import get_model
import os


def predict_category(filename):
    """Predict categories for the given image file path.

    `filename` can be either an absolute path or path relative to project root.
    """
    model = get_model()
    # If filename is relative, attempt to resolve relative to project root
    if not os.path.isabs(filename):
        # try relative to current working directory
        filename = os.path.abspath(filename)

    results = model.predict(filename, verbose=False, show=False)
    class_ids = results[0].boxes.cls.cpu().numpy().astype(int)
    class_list = [results[0].names[i] for i in class_ids]
    if class_list:
        return list(set(class_list))
    return ['']

if __name__ == '__main__':
    path = input("Enter the Path: ")
    try:
        results = MODEL.predict(path)
        class_ids = results[0].boxes.cls.cpu().numpy().astype(int)
        class_list = [results[0].names[i] for i in class_ids]
        print(class_list)
    except:
        print('Path dont exist')