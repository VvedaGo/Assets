using System;
using System.Text;
using UnityEngine;
#if FMS_INPUT_SYSTEM && ENABLE_INPUT_SYSTEM
using UnityEngine.InputSystem;
#endif

namespace FarmMachinery
{
    /// <summary>Keyboard control of the harvest demo: drives the active harvester, moves the camera and shows the key hints.</summary>
    public sealed class FarmHarvestDemo : MonoBehaviour
    {
        private enum View { Chase, Side, Cab }

        [SerializeField] private FarmHarvester[] harvesters = Array.Empty<FarmHarvester>();
        [SerializeField] private Camera view;
        [Tooltip("Centre and size of the drivable ground.")]
        [SerializeField] private Bounds area = new Bounds(Vector3.zero, new Vector3(60f, 10f, 40f));

        private readonly StringBuilder _text = new StringBuilder();
        private GUIStyle _style;
        private View _mode = View.Chase;
        private int _active;
        private bool _help = true;

        public FarmHarvester Active => harvesters[_active];

        private void Start() => PlaceCamera(1f);

        private void Update()
        {
            if (FarmInput.Pressed(FarmKey.NextTractor)) _active = (_active + 1) % harvesters.Length;
            if (FarmInput.Pressed(FarmKey.Camera)) _mode = (View)(((int)_mode + 1) % 3);
            if (FarmInput.Pressed(FarmKey.Help)) _help = !_help;
            if (FarmInput.Pressed(FarmKey.Couple)) Active.ToggleHeader();
            if (FarmInput.Pressed(FarmKey.Lift)) Active.ToggleLift();
            if (FarmInput.Pressed(FarmKey.Use)) Active.ToggleWork();
            if (FarmInput.Pressed(FarmKey.Door) && Active.Door != null) Active.Door.Toggle();
            if (UnloadPressed() && Active.Unload != null) Active.Unload.Toggle();
            if (ServicePressed() && Active.Service != null) Active.Service.Toggle();

            var input = new FarmDriveInput
            {
                Throttle = Axis(FarmKey.Back, FarmKey.Forward),
                Steer = Axis(FarmKey.Left, FarmKey.Right),
                Brake = FarmInput.Held(FarmKey.Brake),
            };
            for (var i = 0; i < harvesters.Length; i++)
            {
                var harvester = harvesters[i];
                var position = harvester.transform.position;
                var rotation = harvester.transform.rotation;
                harvester.Tick(i == _active ? input : new FarmDriveInput { Brake = true }, i == _active, Time.deltaTime);
                if (Inside(harvester.transform.position) || !Inside(position)) continue;
                harvester.transform.SetPositionAndRotation(position, rotation);
            }
        }

        private void LateUpdate() => PlaceCamera(1f - Mathf.Exp(-5f * Time.deltaTime));

        private static float Axis(FarmKey negative, FarmKey positive) =>
            (FarmInput.Held(positive) ? 1f : 0f) - (FarmInput.Held(negative) ? 1f : 0f);

#if FMS_INPUT_SYSTEM && ENABLE_INPUT_SYSTEM
        private static bool UnloadPressed() => Keyboard.current != null && Keyboard.current.uKey.wasPressedThisFrame;
        private static bool ServicePressed() => Keyboard.current != null && Keyboard.current.tKey.wasPressedThisFrame;
#elif ENABLE_LEGACY_INPUT_MANAGER
        private static bool UnloadPressed() => Input.GetKeyDown(KeyCode.U);
        private static bool ServicePressed() => Input.GetKeyDown(KeyCode.T);
#else
        private static bool UnloadPressed() => false;
        private static bool ServicePressed() => false;
#endif

        private bool Inside(Vector3 position) => area.Contains(new Vector3(position.x, area.center.y, position.z));

        private void PlaceCamera(float blend)
        {
            var target = Active.transform;
            Vector3 position, look;
            switch (_mode)
            {
                case View.Side:
                    position = target.position + target.right * -17f + Vector3.up * 6f;
                    look = target.position + Vector3.up * 1.8f;
                    break;
                case View.Cab:
                    position = Active.Seat.position + Vector3.up * 0.72f - target.forward * 0.15f;
                    look = position + target.forward * 6f - Vector3.up * 2f;
                    blend = 1f;
                    break;
                default:
                    position = target.position - target.forward * 15f + target.right * -6f + Vector3.up * 9f;
                    look = target.position + Vector3.up * 1.6f;
                    break;
            }
            var camera = view.transform;
            camera.position = Vector3.Lerp(camera.position, position, blend);
            camera.rotation = Quaternion.Slerp(camera.rotation, Quaternion.LookRotation(look - camera.position), blend);
            view.fieldOfView = _mode == View.Cab ? 62f : 40f;
            view.nearClipPlane = 0.08f;
        }

        private void OnGUI()
        {
            _style = _style ?? new GUIStyle(GUI.skin.box) { alignment = TextAnchor.UpperLeft, fontSize = 15, padding = new RectOffset(12, 12, 10, 10) };
            _text.Clear();
            _text.AppendLine(Active.DisplayName);
            var candidate = Active.FindHeader();
            if (Active.Header != null) _text.AppendLine($"E  drop {Active.Header.DisplayName}");
            else if (candidate != null) _text.AppendLine($"E  attach {candidate.DisplayName}");
            _text.AppendLine(Active.Raised ? "R  lower feeder" : "R  raise feeder");
            _text.AppendLine(Active.Working ? "F  stop working" : "F  start working");
            if (_help)
            {
                _text.AppendLine("W S A D  drive     Space  brake");
                _text.AppendLine("U  unload     T  covers and panels     G  door");
                if (harvesters.Length > 1) _text.AppendLine("Tab  next harvester");
                _text.Append("C  camera     H  hide help");
            }
            var content = new GUIContent(_text.ToString().TrimEnd());
            var size = _style.CalcSize(content);
            GUI.Box(new Rect(16f, 16f, size.x, size.y), content, _style);
        }
    }
}
