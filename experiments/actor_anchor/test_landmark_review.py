import copy
import unittest
from landmark_review import (LANDMARKS, compare_landmark, compare_uncertainty, rectangle_overlap,
                             unique_explicit_candidate, validate_annotation)


class LandmarkReviewTests(unittest.TestCase):
    def annotation(self):
        value={'protocol':'visible_landmarks_v1','images':[{'image_id':'opaque',
            'image_status':'clear','candidates':[{'candidate_id':'a','appearance':'visible figure',
                'controlled_player_identity':'unknown','identity_evidence':None,
                'landmarks':{name:{'status':'unknown','rect':None,'reason':'not observable'}
                             for name in LANDMARKS}}]}]}
        value['images'][0]['candidates'][0]['landmarks']['lowest_visible_sole']['airborne']='unknown'
        return value

    def test_unknown_is_valid_but_never_agreement(self):
        a=self.annotation();image=validate_annotation(a,{'opaque':(320,224)})['opaque']
        point=image['candidates'][0]['landmarks']['head_center']
        self.assertEqual(compare_landmark(point,point),'not_both_visible')
        self.assertIsNone(unique_explicit_candidate(image))
        point.update(status='ambiguous',reason='several unlocalizable possibilities')
        validate_annotation(a,{'opaque':(320,224)})
        self.assertEqual(compare_landmark(point,point),'not_both_visible')

    def test_no_hidden_point_and_no_out_of_bounds_or_boolean_pixel(self):
        for rect,status in (([0,0,1,1],'occluded'),([0,0,320,1],'visible'),
                            ([1,0,0,1],'visible'),([True,0,1,1],'visible')):
            a=self.annotation();a['images'][0]['candidates'][0]['landmarks']['head_center'].update(status=status,rect=rect)
            with self.assertRaises(ValueError):validate_annotation(a,{'opaque':(320,224)})

    def test_duplicate_missing_or_unknown_image_rejected(self):
        a=self.annotation();a['images'].append(copy.deepcopy(a['images'][0]))
        with self.assertRaises(ValueError):validate_annotation(a,{'opaque':(320,224),'other':(320,224)})
        with self.assertRaises(ValueError):validate_annotation(self.annotation(),{})

    def test_explicit_identity_needs_cue_and_cannot_be_multiple(self):
        a=self.annotation();c=a['images'][0]['candidates'][0];c['controlled_player_identity']='explicit'
        with self.assertRaises(ValueError):validate_annotation(a,{'opaque':(320,224)})
        c['identity_evidence']='visible marker';c['candidate_id']='a'
        image=validate_annotation(a,{'opaque':(320,224)})['opaque'];self.assertIsNotNone(unique_explicit_candidate(image))
        other=copy.deepcopy(c);other['candidate_id']='b';image['candidates'].append(other)
        self.assertIsNone(unique_explicit_candidate(image))

    def test_uncertainty_intersection_boundary_and_ambiguity(self):
        self.assertTrue(rectangle_overlap([0,0,2,2],[2,2,3,3]))
        self.assertFalse(rectangle_overlap([0,0,1,1],[2,2,3,3]))
        first={'status':'visible','rect':[0,0,2,2]};second={'status':'ambiguous','rect':[0,0,2,2]}
        self.assertEqual(compare_landmark(first,second),'not_both_visible')
        self.assertEqual(compare_uncertainty(first,second),'overlap')
        self.assertEqual(compare_uncertainty(first,{'status':'unknown','rect':None}),'unlocalized')

    def test_airborne_is_required_and_finite(self):
        for value in (None,'maybe',True):
            a=self.annotation();a['images'][0]['candidates'][0]['landmarks']['lowest_visible_sole']['airborne']=value
            with self.assertRaises(ValueError):validate_annotation(a,{'opaque':(320,224)})
        for value in ('yes','no','unknown'):
            a=self.annotation();a['images'][0]['candidates'][0]['landmarks']['lowest_visible_sole']['airborne']=value
            validate_annotation(a,{'opaque':(320,224)})
