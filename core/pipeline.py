import cv2, os, uuid
from .detector import Detector
from .captioner import Captioner
from .reasoning import fault_score, verification_layer, normalize_fault, is_vehicle
from .annotate import draw_annotations
from .geometry import iou
from .db import MongoDB   # ✅ ADD THIS


class Pipeline:
    def __init__(self, yolo_weights, caption_model, storage_dir):
        self.det = Detector(yolo_weights)
        self.cap = Captioner(caption_model)
        self.storage = storage_dir
        self.db = MongoDB()   # ✅ ADD THIS
        os.makedirs(self.storage, exist_ok=True)

    def run(self, img_path):
        img = cv2.imread(img_path)
        objects = self.det.detect(img)

        # Step 1: BLIP caption
        raw_caption = self.cap.caption(img)

        # Step 2: Create enhanced forensic caption
        caption = self._generate_scene_caption(objects, raw_caption)

        # Step 3: Fault estimation
        vehicle_idxs = [i for i, o in enumerate(objects) if is_vehicle(o)]
        primary_fault = fault_score(objects, caption)
        verified_fault = verification_layer(primary_fault, objects)
        fault = normalize_fault(verified_fault)

        # Step 4: Annotated output image
        annotated = draw_annotations(img, objects, fault, vehicle_idxs)
        out_id = str(uuid.uuid4())[:8]
        out_img = os.path.join(self.storage, f"{out_id}_annotated.jpg")
        cv2.imwrite(out_img, annotated)

        # Step 5: Explanation
        expl = self._verbalize(objects, caption, fault, vehicle_idxs)

        # ✅ STEP 6: SAVE TO MONGODB CLOUD
        case_data = {
            "case_id": out_id,
            "image_path": img_path,
            "output_image": out_img,
            "caption": caption,
            "fault": [
                {
                    "vehicle_index": vi,
                    "label": objects[vi]["name"],
                    "percent": fault.get(k, 0.0)
                }
                for k, vi in enumerate(vehicle_idxs)
            ],
            "objects": objects,
            "explanation": expl
        }

        self.db.save_case(case_data)   # ✅ THIS LINE FIXES YOUR ERROR
        print("[MongoDB] Case saved:", out_id)

        return {
            "id": out_id,
            "caption": caption,
            "fault": case_data["fault"],
            "image_out": out_img,
            "objects": objects,
            "explanation": expl
        }

    # ------------------------------------------------------------
    #            UNIQUE FORENSIC SCENE CAPTION MAKER
    # ------------------------------------------------------------
    def _generate_scene_caption(self, objects, raw_caption):
        vehicles = [o for o in objects if o["name"] in {"car","truck","bus","motorcycle","bicycle","van"}]
        persons = [o for o in objects if o["name"] == "person"]

        pieces = []

        if len(vehicles) == 0:
            pieces.append("no vehicles clearly visible")
        elif len(vehicles) == 1:
            pieces.append("a single vehicle present")
        else:
            pieces.append(f"{len(vehicles)} vehicles present")

        for o in vehicles:
            if o["name"] == "motorcycle":
                x1, y1, x2, y2 = o["box"]
                w = abs(x2 - x1)
                h = abs(y2 - y1)
                if w > h * 1.2:
                    pieces.append("a motorcycle appears fallen or slid on the road")

        if len(persons) > 0:
            pieces.append(f"{len(persons)} pedestrian(s) nearby")

        max_ov = 0
        for i in range(len(vehicles)):
            for j in range(i + 1, len(vehicles)):
                ov = iou(vehicles[i]["box"], vehicles[j]["box"])
                max_ov = max(max_ov, ov)

        if max_ov > 0.25:
            pieces.append("heavy collision detected")
        elif max_ov > 0.10:
            pieces.append("moderate impact observed")
        elif max_ov > 0.02:
            pieces.append("minor vehicle contact")

        final_caption = f"{raw_caption}, with {', '.join(pieces)}."
        return final_caption

    # ------------------------------------------------------------
    #                   HUMAN EXPLANATION TEXT
    # ------------------------------------------------------------
    def _verbalize(self, objects, caption, fault, vids):
        if not vids:
            return f"{caption}. No vehicles detected clearly."

        top_local_idx = max(fault, key=lambda x: fault[x])
        real_obj_idx = vids[top_local_idx]
        label = objects[real_obj_idx]["name"]

        return (
            f"Scene: {caption}. Based on object positioning, overlap analysis, "
            f"and forensic heuristics, the {label} is determined to be primarily at fault. "
            f"Fault percentages reflect the relative contribution of each vehicle."
        )
