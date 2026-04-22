import cv2
import mediapipe as mp
import math
import time
import sys
import winsound

def save_score(count):
    with open("score.txt", "w") as f:
        f.write(str(count))

# 🔥 Difficulty
level = sys.argv[1] if len(sys.argv) > 1 else "medium"

if level == "easy":
    duration = 60
elif level == "hard":
    duration = 15
else:
    duration = 30

webcam = cv2.VideoCapture(0)
webcam.set(3, 1280)
webcam.set(4, 720)

# 🔥 Fullscreen
cv2.namedWindow("Game", cv2.WND_PROP_FULLSCREEN)
cv2.setWindowProperty("Game", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

mp_pose = mp.solutions.pose

count = 0
stage = None
user_center_x = None  # 🔥 single user lock

start_time = time.time()

def calculate_angle(A, B, C):
    Ax, Ay = A
    Bx, By = B
    Cx, Cy = C

    dot = (Ax-Bx)*(Cx-Bx) + (Ay-By)*(Cy-By)
    mag1 = math.sqrt((Ax-Bx)**2 + (Ay-By)**2)
    mag2 = math.sqrt((Cx-Bx)**2 + (Cy-By)**2)

    angle = math.acos(dot/(mag1*mag2))
    return int(math.degrees(angle))


# 🔥 Countdown
for i in range(3, 0, -1):
    ret, frame = webcam.read()
    frame = cv2.flip(frame, 1)
    cv2.putText(frame, str(i), (600,300),
                cv2.FONT_HERSHEY_SIMPLEX, 4, (0,0,255), 5)
    cv2.imshow("Game", frame)
    cv2.waitKey(1000)


with mp_pose.Pose() as pose:
    while True:
        ret, frame = webcam.read()
        frame = cv2.flip(frame,1)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = pose.process(rgb)

        h, w, _ = frame.shape

        elapsed = int(time.time() - start_time)
        remaining = duration - elapsed

        if result.pose_landmarks:
            lm = result.pose_landmarks.landmark

            # 🔥 Nose center for tracking
            nose = lm[0]
            cx = int(nose.x * w)

            if user_center_x is None:
                user_center_x = cx  # lock first user

            # 🔥 Ignore second person
            if abs(cx - user_center_x) > 120:
                cv2.putText(frame, "ONLY 1 PLAYER!", (400,50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 3)
                cv2.imshow("Game", frame)
                continue

            rw = lm[16]
            re = lm[14]
            rs = lm[12]

            x1,y1 = int(rw.x*w), int(rw.y*h)
            x2,y2 = int(re.x*w), int(re.y*h)
            x3,y3 = int(rs.x*w), int(rs.y*h)

            angle = calculate_angle((x1,y1),(x2,y2),(x3,y3))

            # 🔥 Counter logic
            if angle > 150:
                stage = "UP"
            if angle < 50 and stage=="UP":
                stage = "DOWN"
                count += 1
                winsound.Beep(800,100)

            # Draw
            cv2.line(frame,(x1,y1),(x2,y2),(255,0,0),3)
            cv2.line(frame,(x2,y2),(x3,y3),(255,0,0),3)

        # UI
        cv2.putText(frame,f"COUNT: {count}",(50,50),
                    cv2.FONT_HERSHEY_SIMPLEX,1,(255,255,255),3)

        cv2.putText(frame,f"TIME: {remaining}",(50,100),
                    cv2.FONT_HERSHEY_SIMPLEX,1,(0,255,255),3)

        # 🔥 TIME UP
        if remaining <= 0:
            winsound.Beep(500,500)
            cv2.putText(frame,"TIME UP!",(400,300),
                        cv2.FONT_HERSHEY_SIMPLEX,2,(0,0,255),4)

            cv2.putText(frame,f"FINAL COUNT: {count}",(350,400),
                        cv2.FONT_HERSHEY_SIMPLEX,1,(255,255,255),3)

            cv2.imshow("Game",frame)
            cv2.waitKey(2000)
            break

        cv2.imshow("Game",frame)

        # 🔥 Manual Exit
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or key == 27:
            break

webcam.release()
cv2.destroyAllWindows()