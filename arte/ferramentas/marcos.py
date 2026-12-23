"""Pontos do rosto (478) medidos neste computador, sem internet. Uso: python marcos.py imagem.png saida.npz [desenho.png]"""
import sys, os, numpy as np
os.environ['GLOG_minloglevel'] = '3'; os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
import cv2, mediapipe as mp
im = cv2.imread(sys.argv[1]); h, w = im.shape[:2]; k = max(1, int(1024/max(h, w))); g = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
with mp.solutions.face_mesh.FaceMesh(static_image_mode=True, max_num_faces=1, refine_landmarks=True, min_detection_confidence=.3) as f: r = f.process(cv2.cvtColor(g, cv2.COLOR_BGR2RGB))
if not r.multi_face_landmarks: sys.exit('SEM ROSTO')
p = np.array([[q.x*w, q.y*h, q.z*w] for q in r.multi_face_landmarks[0].landmark]); np.savez(sys.argv[2], p=p, tam=(w, h)); print('pontos', p.shape, 'caixa', p.min(0).round(1), p.max(0).round(1))
if len(sys.argv) > 3:
    d = cv2.resize(im, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
    for a, b in mp.solutions.face_mesh.FACEMESH_CONTOURS: cv2.line(d, tuple(int(v*3) for v in p[a, :2]), tuple(int(v*3) for v in p[b, :2]), (0, 255, 0), 1, cv2.LINE_AA)
    for q in p: cv2.circle(d, (int(q[0]*3), int(q[1]*3)), 2, (255, 200, 0), -1)
    cv2.imwrite(sys.argv[3], d)
