"""Validate image-only annotations; agreement is not semantic/hardware truth."""
LANDMARKS = ('head_center', 'pelvis_midline', 'lowest_visible_sole')
STATUSES = ('visible', 'ambiguous', 'occluded', 'unknown')


def validate_annotation(annotation, image_sizes):
    if not isinstance(annotation, dict) or annotation.get('protocol') != 'visible_landmarks_v1':
        raise ValueError('annotation protocol')
    images = annotation.get('images')
    if not isinstance(images, list) or len(images) != len(image_sizes):
        raise ValueError('annotation image coverage')
    found = set()
    for image in images:
        identity = image.get('image_id')
        if identity not in image_sizes or identity in found:
            raise ValueError('unknown or duplicate image')
        found.add(identity)
        if image.get('image_status') not in ('clear', 'ambiguous', 'unreadable', 'candidate_overflow'):
            raise ValueError('image status')
        candidates = image.get('candidates')
        if not isinstance(candidates, list) or len(candidates) > 8:
            raise ValueError('candidate bound')
        candidate_ids = set()
        width, height = image_sizes[identity]
        for candidate in candidates:
            name = candidate.get('candidate_id')
            if not isinstance(name, str) or not name or name in candidate_ids:
                raise ValueError('candidate identity')
            candidate_ids.add(name)
            if not isinstance(candidate.get('appearance'), str) or not candidate['appearance'].strip():
                raise ValueError('missing appearance evidence')
            player = candidate.get('controlled_player_identity')
            if player not in ('explicit', 'unknown'):
                raise ValueError('semantic identity status')
            if player == 'explicit' and not candidate.get('identity_evidence'):
                raise ValueError('missing explicit identity evidence')
            landmarks = candidate.get('landmarks')
            if not isinstance(landmarks, dict) or set(landmarks) != set(LANDMARKS):
                raise ValueError('landmark coverage')
            if landmarks['lowest_visible_sole'].get('airborne') not in ('yes', 'no', 'unknown'):
                raise ValueError('sole airborne status')
            for landmark in landmarks.values():
                status, rect = landmark.get('status'), landmark.get('rect')
                if status not in STATUSES or not isinstance(landmark.get('reason'), str):
                    raise ValueError('landmark status/evidence')
                if status in ('unknown', 'occluded'):
                    if rect is not None or not landmark['reason'].strip():
                        raise ValueError('hidden anatomy must remain unlocalized')
                elif status == 'ambiguous' and rect is None:
                    if not landmark['reason'].strip():
                        raise ValueError('unlocalized ambiguity needs explanation')
                elif (not isinstance(rect, list) or len(rect) != 4 or
                      any(type(v) is not int for v in rect) or
                      not 0 <= rect[0] <= rect[2] < width or
                      not 0 <= rect[1] <= rect[3] < height):
                    raise ValueError('landmark uncertainty rectangle')
    return {image['image_id']: image for image in images}


def rectangle_overlap(first, second):
    return (max(first[0], second[0]) <= min(first[2], second[2]) and
            max(first[1], second[1]) <= min(first[3], second[3]))


def compare_landmark(first, second):
    """Never turn unknown/ambiguous correspondence into definite agreement."""
    if first['status'] != 'visible' or second['status'] != 'visible':
        return 'not_both_visible'
    return 'overlap' if rectangle_overlap(first['rect'], second['rect']) else 'disjoint'


def compare_uncertainty(first, second):
    """Localization consistency only, including explicitly ambiguous regions."""
    if first['rect'] is None or second['rect'] is None:
        return 'unlocalized'
    return 'overlap' if rectangle_overlap(first['rect'], second['rect']) else 'disjoint'


def unique_explicit_candidate(image):
    candidates = [c for c in image['candidates'] if c['controlled_player_identity'] == 'explicit']
    return candidates[0] if len(candidates) == 1 else None
