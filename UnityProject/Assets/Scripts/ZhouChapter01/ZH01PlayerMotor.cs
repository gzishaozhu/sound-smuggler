using System;
using UnityEngine;

namespace SoundSmuggler
{
    [RequireComponent(typeof(CharacterController))]
    public sealed class ZH01PlayerMotor : MonoBehaviour
    {
        public Camera viewCamera;
        public ZH01ChapterSession session;
        public GameObject fullBodyVisual, firstPersonHandsAndRecorder;
        public bool inputBlocked;
        public bool suppressPhysicalInput;
        public float attackCooldown = .65f;
        public Func<int, bool> AttackRequested;
        public Action<Vector3,float> NoiseEmitted;
        public Action<float, bool> LocomotionUpdated;
        public Action<bool,float> AirPoseUpdated;
        public ZH01JueyingWater JueyingWater;
        public Action<bool,bool> SurfacePoseUpdated;
        public bool Swimming {get;private set;}
        float stairPoseUntil;
        public bool JueyingMotion;
        internal const int PunchCycle = -1, KickCycle = -2, SwordCycle = -3;
        public ZH01JumpPosePhase JumpPose {get;} = new ZH01JumpPosePhase();
        public bool ThirdPerson { get; private set; } = true;
        public CharacterController Controller { get; private set; }
        public float VerticalSpeed=>vertical;
        float pitch, vertical = -2, nextAttack;
        float nextFootstep;
        readonly RaycastHit[] cameraHits = new RaycastHit[32];
        int tightCameraShoulder;
        internal bool alternateShoulderEnabled = true;
        Renderer[] cameraGuardEquipment = System.Array.Empty<Renderer>();
        readonly System.Collections.Generic.Dictionary<Renderer, UnityEngine.Rendering.ShadowCastingMode>
            nearCameraBodyShadows = new System.Collections.Generic.Dictionary<Renderer, UnityEngine.Rendering.ShadowCastingMode>();

        void SetNearCameraBodyVisibility(bool hideBody)
        {
            if (!hideBody)
            {
                if (nearCameraBodyShadows.Count == 0) return;
                foreach (var pair in nearCameraBodyShadows)
                    if (pair.Key) pair.Key.shadowCastingMode = pair.Value;
                nearCameraBodyShadows.Clear();
                ResetNearCameraHistory();
                return;
            }

            if (nearCameraBodyShadows.Count != 0 || !fullBodyVisual) return;
            if (bodyRenderers == null) bodyRenderers = fullBodyVisual.GetComponentsInChildren<Renderer>(true);
            foreach (var item in bodyRenderers)
            {
                if (!item) continue;
                nearCameraBodyShadows.Add(item, item.shadowCastingMode);
                item.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.ShadowsOnly;
            }
            if (nearCameraBodyShadows.Count > 0) ResetNearCameraHistory();
        }

        void ResetNearCameraHistory()
        {
            if (viewCamera && viewCamera.TryGetComponent<UnityEngine.Rendering.PostProcessing.PostProcessLayer>(out var post))
                post.ResetHistory();
        }

        void OnDisable() => SetNearCameraBodyVisibility(false);

        internal void SetCameraGuardEquipment(ZH01GuardAgent[] guards)
        {
            var equipment = new System.Collections.Generic.List<Renderer>();
            foreach (var guard in guards)
                foreach (var item in guard.GetComponentsInChildren<MeshRenderer>(true))
                    if (item.name == "OriginalPole_Rigid")
                        equipment.Add(item);
            cameraGuardEquipment = equipment.ToArray();
        }
        Renderer[] bodyRenderers;
        public bool smoothStepCamera=true;


        void Awake()
        {
            Controller = GetComponent<CharacterController>();
            Controller.height = 1.8f; Controller.radius = .3f; Controller.center = Vector3.up * .9f;
            Controller.stepOffset = .3f; Controller.slopeLimit = 46; Controller.skinWidth = .015f; Controller.minMoveDistance = 0;
        }
        public void RestoreCheckpoint(Vector3 p)
        {
            Controller.enabled = false; transform.position = p; Controller.enabled = true; vertical = -2;
            Physics.SyncTransforms();
            Swimming=false;stairPoseUntil=0;

            JumpPose.Reset();if(AirPoseUpdated!=null)AirPoseUpdated(false,0);
        }
        void Update()
        {
            bool blocked = suppressPhysicalInput || inputBlocked || !session || !session.IsReady || session.hud.Paused || !session.Rules.Alive || session.Rules.Frozen;
            if (blocked) { if (LocomotionUpdated != null) LocomotionUpdated(0, Controller.isGrounded); return; }
            if (!viewCamera) { SetNearCameraBodyVisibility(false); return; }
            if (Cursor.lockState != CursorLockMode.Locked)
            {
                // A click that only captures the pointer must not also attack.
                if (Input.GetMouseButtonDown(0)) { Cursor.lockState = CursorLockMode.Locked; Cursor.visible = false; }
                return;
            }
            var options = ArchiveV20Progression.ForSession(session.Rules.Data.guest).Options;
            float sensitivity = options.mouseSensitivity * 1.5f;
            transform.Rotate(0, Input.GetAxisRaw("Mouse X") * sensitivity, 0);
            pitch = Mathf.Clamp(pitch + Input.GetAxisRaw("Mouse Y") * sensitivity * (options.invertY ? 1 : -1), -80, 80);
            if (ArchiveBindings.Down("view")) ToggleView();
            Vector2 input = Vector2.ClampMagnitude(ArchiveBindings.Movement, 1);
            Vector3 direction = transform.right * input.x + transform.forward * input.y;
            float speed = ArchiveBindings.Held("sprint") ? 5.3f : 3.5f;
            float dt = Mathf.Min(Time.deltaTime, 1f/3f);
            Drive(direction,speed,ArchiveBindings.Down("jump"),dt);
            if (Swimming || Time.time < nextAttack || AttackRequested == null) return;

            int? strike = ReadStrikeInput();
            if (strike.HasValue && AttackRequested(strike.Value))
            {
                nextAttack = Time.time + Mathf.Max(.1f, attackCooldown);
                session.Rules.Interrupt();
            }
        }

        int? ReadStrikeInput()
        {
            if (JueyingMotion)
            {
                bool control = Input.GetKey(KeyCode.LeftControl) || Input.GetKey(KeyCode.RightControl);
                if (control)
                {
                    if (Input.GetKeyDown(KeyCode.Keypad1)) return 10;
                    if (Input.GetKeyDown(KeyCode.Keypad2)) return 11;
                    if (Input.GetKeyDown(KeyCode.Keypad3)) return 12;
                    if (Input.GetKeyDown(KeyCode.Keypad4)) return 13;
                }
                else
                {
                    if (Input.GetKeyDown(KeyCode.Keypad4)) return KickCycle;
                    if (Input.GetKeyDown(KeyCode.Keypad6)) return SwordCycle;
                    if (Input.GetKeyDown(KeyCode.Keypad0)) return 9;
                }
            }

            return ArchiveBindings.Down("attack") ? (int?)PunchCycle : null;
        }
        // Shared physical movement path for keyboard input and opt-in automated traversal.
        // Never sets transform.position; collisions and gravity remain authoritative.
        public void Drive(Vector3 direction,float speed,bool jump,float dt)
        {
            if(!session||!session.IsReady||session.hud.Paused||!session.Rules.Alive||session.Rules.Frozen)return;
            // Preserve the same simulation time as Animator/NavMeshAgent. Each collision sweep stays <=20ms.
            direction=Vector3.ClampMagnitude(new Vector3(direction.x,0,direction.z),1);dt=Mathf.Clamp(dt,0,1f/3f);
            float waterHeight=0;
            Swimming=JueyingWater!=null&&JueyingWater.TrySurface(transform.position,Swimming,out waterHeight);
            if(Swimming)
            {
                vertical=0;JumpPose.Reset();
                var y=Mathf.Clamp((waterHeight-.82f-transform.position.y)*5,-2f,2f);
                Controller.Move((direction*2.1f+Vector3.up*y)*dt);
                AirPoseUpdated?.Invoke(false,0);SurfacePoseUpdated?.Invoke(false,true);
                LocomotionUpdated?.Invoke(direction.magnitude*2.1f,false);return;
            }
            if (Controller.isGrounded && vertical < 0) vertical = -2;
            if (Controller.isGrounded && jump) { vertical = 5;JumpPose.Begin(vertical); }
            Vector3 startPosition=transform.position;
            int steps = Mathf.Max(1, Mathf.CeilToInt(dt / .02f));
            for (int i = 0; i < steps; i++)
            {
                float step = dt / steps; vertical -= 9.81f * step;
                var collision=Controller.Move(direction * (speed * step) + Vector3.up * (vertical * step));
                vertical=ZH01VerticalMotion.Resolve(vertical,collision);
            }
            var displacement=transform.position-startPosition;
            float actualSpeed=dt>.00001f?new Vector2(displacement.x,displacement.z).magnitude/dt:0;
            JumpPose.Tick(vertical,Controller.isGrounded,dt);
            if(JueyingMotion&&Controller.isGrounded&&!JumpPose.Active&&actualSpeed>.5f&&displacement.y>.025f)
            {
                // A discrete rise with horizontal ground and a forward riser distinguishes steps from most ramps.
                if(Physics.Raycast(transform.position+Vector3.up*.28f,Vector3.down,out var tread,.45f,Physics.DefaultRaycastLayers,QueryTriggerInteraction.Ignore)&&tread.normal.y>.96f)
                    stairPoseUntil=Time.time+.28f;
            }
            SurfacePoseUpdated?.Invoke(Controller.isGrounded&&actualSpeed>.35f&&Time.time<stairPoseUntil,false);
            if(AirPoseUpdated!=null)AirPoseUpdated(JumpPose.Active,JumpPose.Normalized);
            if (LocomotionUpdated != null) LocomotionUpdated(actualSpeed, Controller.isGrounded);
            if (Controller.isGrounded && actualSpeed > .12f && Time.time >= nextFootstep && NoiseEmitted != null)
            { nextFootstep = Time.time + (actualSpeed > 4 ? .3f : .5f); NoiseEmitted(transform.position, (actualSpeed > 4 ? 10 : 4) * session.Stats.noiseMultiplier); }
        }
        public void AimAt(Vector3 target)
        {
            var delta=target-(transform.position+Vector3.up*1.65f);
            if(delta.sqrMagnitude<.001f)return;
            transform.rotation=Quaternion.Euler(0,Mathf.Atan2(delta.x,delta.z)*Mathf.Rad2Deg,0);
            pitch=Mathf.Clamp(-Mathf.Asin(delta.normalized.y)*Mathf.Rad2Deg,-80,80);
        }
        public void ToggleView()
        {
            if (ThirdPerson && !firstPersonHandsAndRecorder)
            { if (session && session.hud) session.hud.Notify("第一人称手持视图仍待接入，暂保留第三人称"); return; }
            ThirdPerson = !ThirdPerson;
            ApplyVisualMode();
        }
        public void ApplyVisualMode()
        {
            if (fullBodyVisual)
            {
                // Keep Animator/bones alive for first-person arms; hide only body renderers.
                if (bodyRenderers == null) bodyRenderers = fullBodyVisual.GetComponentsInChildren<Renderer>(true);
                foreach (var r in bodyRenderers) { r.enabled = ThirdPerson; var skin = r as SkinnedMeshRenderer; if (skin) skin.updateWhenOffscreen = true; }
                foreach (var animator in fullBodyVisual.GetComponentsInChildren<Animator>(true)) { animator.cullingMode = AnimatorCullingMode.AlwaysAnimate; animator.applyRootMotion = false; }
            }
            if (firstPersonHandsAndRecorder) firstPersonHandsAndRecorder.SetActive(!ThirdPerson);
        }
        void LateUpdate()
        {
            if (!viewCamera) { SetNearCameraBodyVisibility(false); return; }
            Quaternion rotation = transform.rotation * Quaternion.Euler(pitch, 0, 0);
            Vector3 pivot = transform.position + Vector3.up * 1.65f;
            viewCamera.transform.rotation = rotation;
            if (!ThirdPerson)
            {
                tightCameraShoulder = 0;
                SetNearCameraBodyVisibility(false);
                viewCamera.transform.position = pivot;
                return;
            }
            Vector3 forward = rotation * Vector3.forward;
            float near = viewCamera.nearClipPlane;
            float distance = ResolveThirdPersonCamera(pivot, rotation * new Vector3(.35f, .12f, -2.8f),
                forward, near, out Vector3 eye);
            const float keepBodyVisible = .86f;
            const float recoverPreferredShoulder = 1.25f;
            if (tightCameraShoulder != 0 && distance >= recoverPreferredShoulder)
                tightCameraShoulder = 0;
            if (!alternateShoulderEnabled) tightCameraShoulder = 0;
            if (alternateShoulderEnabled && (distance < keepBodyVisible || tightCameraShoulder != 0))
            {
                // Keep the current shoulder while the preferred one is still close to an obstacle.
                int first = tightCameraShoulder != 0 ? tightCameraShoulder : -1;
                for (int choice = 0; choice < 2; choice++)
                {
                    int side = choice == 0 ? first : -first;
                    Vector3 offset = rotation * new Vector3(.95f * side, .23f, -2.55f);
                    float available = ResolveThirdPersonCamera(pivot, offset, forward, near, out Vector3 alternate);
                    if (available < 1.05f || available <= distance + .08f) continue;
                    distance = available;
                    eye = alternate;
                    tightCameraShoulder = side;
                    break;
                }
            }
            SetNearCameraBodyVisibility(distance < (nearCameraBodyShadows.Count == 0 ? .65f : .8f));
            viewCamera.transform.position = eye;
        }

        float ResolveThirdPersonCamera(Vector3 pivot, Vector3 offset, Vector3 forward, float near, out Vector3 eye)
        {
            float distance = offset.magnitude;
            Vector3 direction = offset / distance;
            int count = Physics.SphereCastNonAlloc(pivot, .16f, direction, cameraHits, distance, ~0, QueryTriggerInteraction.Ignore);
            if (count == cameraHits.Length) distance = .2f;
            for (int i = 0; i < count; i++)
            {
                var hit = cameraHits[i]; if (hit.transform.IsChildOf(transform)) continue;
                distance = Mathf.Min(distance, Mathf.Max(.1f, hit.distance - .1f));
            }
            // The authored pole extends outside the guard capsule. Use its
            // world bounds only when it actually crosses the near plane.
            eye = pivot + direction * distance;
            foreach (var item in cameraGuardEquipment)
            {
                if (!item || !item.enabled || !item.gameObject.activeInHierarchy) continue;
                var bounds = item.bounds;
                if (bounds.SqrDistance(eye) > .35f * .35f) continue;
                var extent = bounds.extents;
                float radius = Vector3.Dot(extent, new Vector3(Mathf.Abs(forward.x), Mathf.Abs(forward.y), Mathf.Abs(forward.z)));
                float depth = Vector3.Dot(bounds.center - eye, forward);
                if (depth - radius > near || depth + radius < near) continue;
                bounds.Expand(.20f);
                if (bounds.Contains(pivot) || !bounds.IntersectRay(new Ray(pivot, direction), out float entry)) continue;
                distance = Mathf.Min(distance, Mathf.Max(.1f, entry - near - .05f));
                eye = pivot + direction * distance;
            }
            return distance;
        }
    }
}
