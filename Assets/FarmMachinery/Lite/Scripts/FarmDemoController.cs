using System;
using System.Text;
using UnityEngine;

namespace FarmMachinery
{
    /// <summary>Keyboard control of the playable demo: drives the active tractor, moves the camera and shows the key hints.</summary>
    public sealed class FarmDemoController : MonoBehaviour
    {
        private enum View { Chase, Side, Cab }

        [SerializeField] private FarmVehicle[] tractors = Array.Empty<FarmVehicle>();
        [SerializeField] private Camera view;
        [Tooltip("Centre and size of the drivable ground.")]
        [SerializeField] private Bounds area = new Bounds(Vector3.zero, new Vector3(56f, 10f, 36f));

        private readonly StringBuilder _text = new StringBuilder();
        private GUIStyle _style;
        private View _mode = View.Chase;
        private int _active;
        private bool _help = true;
        private FarmImplement _waitingForLift;

        public FarmVehicle Active => tractors[_active];

        private void Start() => PlaceCamera(1f);

        private void Update()
        {
            if (FarmInput.Pressed(FarmKey.NextTractor)) _active = (_active + 1) % tractors.Length;
            if (FarmInput.Pressed(FarmKey.Camera)) _mode = (View)(((int)_mode + 1) % 3);
            if (FarmInput.Pressed(FarmKey.Help)) _help = !_help;
            if (FarmInput.Pressed(FarmKey.Couple)) Active.Hitch.ToggleCoupling();
            if (FarmInput.Pressed(FarmKey.Lift)) Active.Linkage.Toggle();
            if (FarmInput.Pressed(FarmKey.Use)) UseImplement();
            if (FarmInput.Pressed(FarmKey.Door) && Active.Door != null) Active.Door.Toggle();

            var input = new FarmDriveInput
            {
                Throttle = Axis(FarmKey.Back, FarmKey.Forward),
                Steer = Axis(FarmKey.Left, FarmKey.Right),
                Brake = FarmInput.Held(FarmKey.Brake),
            };
            for (var i = 0; i < tractors.Length; i++)
            {
                var tractor = tractors[i];
                var before = tractor.transform.position;
                var rotation = tractor.transform.rotation;
                tractor.Tick(i == _active ? input : new FarmDriveInput { Brake = true }, i == _active, Time.deltaTime);
                if (Inside(tractor.transform.position) || !Inside(before)) continue;
                tractor.transform.SetPositionAndRotation(before, rotation);
            }
        }

        private void LateUpdate()
        {
            RunWaitingMechanism();
            PlaceCamera(1f - Mathf.Exp(-5f * Time.deltaTime));
        }

        private static float Axis(FarmKey negative, FarmKey positive) =>
            (FarmInput.Held(positive) ? 1f : 0f) - (FarmInput.Held(negative) ? 1f : 0f);

        private bool Inside(Vector3 position) => area.Contains(new Vector3(position.x, area.center.y, position.z));

        private void UseImplement()
        {
            foreach (var implement in Active.Hitch.Attached)
            {
                if (implement.Mechanism == null) continue;
                if (implement.MechanismNeedsLift && !Active.Linkage.FullyRaised)
                {
                    if (!Active.Linkage.Raised) Active.Linkage.Toggle();
                    _waitingForLift = implement;
                }
                else implement.Mechanism.Toggle();
            }
        }

        /// <summary>A turnover that was asked for with the linkage down runs as soon as the linkage is up.</summary>
        private void RunWaitingMechanism()
        {
            if (_waitingForLift == null) return;
            var owner = _waitingForLift.Owner;
            var tractor = Array.Find(tractors, t => t.Hitch == owner);
            if (tractor == null || !tractor.Linkage.Raised) _waitingForLift = null;
            else if (tractor.Linkage.FullyRaised)
            {
                _waitingForLift.Mechanism.Toggle();
                _waitingForLift = null;
            }
        }

        private void PlaceCamera(float blend)
        {
            var target = Active.transform;
            Vector3 position, look;
            switch (_mode)
            {
                case View.Side:
                    position = target.position + target.right * -13f + Vector3.up * 5f;
                    look = target.position + Vector3.up * 1.2f - target.forward * 1.5f;
                    break;
                case View.Cab:
                    position = Active.Seat.position + Vector3.up * 0.72f - target.forward * 0.18f;
                    look = position + target.forward * 6f - Vector3.up * 1.6f;
                    blend = 1f;
                    break;
                default:
                    position = target.position - target.forward * 11f + target.right * -4f + Vector3.up * 6.5f;
                    look = target.position + Vector3.up * 1.2f;
                    break;
            }
            var camera = view.transform;
            camera.position = Vector3.Lerp(camera.position, position, blend);
            var rotation = Quaternion.LookRotation(look - camera.position);
            camera.rotation = Quaternion.Slerp(camera.rotation, rotation, blend);
            view.fieldOfView = _mode == View.Cab ? 62f : 40f;
            view.nearClipPlane = 0.08f;
        }

        private void OnGUI()
        {
            _style = _style ?? new GUIStyle(GUI.skin.box) { alignment = TextAnchor.UpperLeft, fontSize = 15, padding = new RectOffset(12, 12, 10, 10) };
            _text.Clear();
            _text.AppendLine(Active.DisplayName);
            var candidate = Active.Hitch.FindCandidate();
            if (candidate != null) _text.AppendLine($"E  couple {candidate.DisplayName}");
            else
                foreach (var implement in Active.Hitch.Attached)
                {
                    _text.AppendLine("E  uncouple");
                    break;
                }
            if (Active.Hitch.Mounted != null) _text.AppendLine(Active.Linkage.Raised ? "R  lower linkage" : "R  raise linkage");
            foreach (var implement in Active.Hitch.Attached)
                if (implement.Mechanism != null)
                {
                    _text.AppendLine($"F  {implement.Mechanism.Label}");
                    break;
                }
            if (_help)
            {
                _text.AppendLine("W S A D  drive     Space  brake");
                _text.AppendLine("R  linkage     G  door     C  camera");
                if (tractors.Length > 1) _text.AppendLine("Tab  next tractor");
                _text.Append("H  hide help");
            }
            var content = new GUIContent(_text.ToString().TrimEnd());
            var size = _style.CalcSize(content);
            GUI.Box(new Rect(16f, 16f, size.x, size.y), content, _style);
        }
    }
}
