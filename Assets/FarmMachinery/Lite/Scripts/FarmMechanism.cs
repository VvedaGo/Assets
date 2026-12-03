using System;
using UnityEngine;

namespace FarmMachinery
{
    /// <summary>One moving part of a mechanism: rotation about a local axis and/or a shift, from the rest pose to the open pose.</summary>
    [Serializable]
    public sealed class FarmMotion
    {
        public Transform part;
        public Vector3 axis = Vector3.right;
        public float angle;
        public Vector3 shift;
        [Tooltip("Shift added half way through and gone again at the end (lifting a part over an obstacle).")]
        public Vector3 arc;
        [Range(0f, 0.9f)] public float delay;

        [NonSerialized] public Quaternion RestRotation;
        [NonSerialized] public Vector3 RestPosition;
    }

    /// <summary>
    /// A two-state mechanism (tipping body and tailgate, folding booms, a turnover plough, a door): all motions run from rest
    /// to open over <see cref="duration"/> seconds, each one after its own delay.
    /// </summary>
    public sealed class FarmMechanism : MonoBehaviour
    {
        [SerializeField] private string label = "mechanism";
        [SerializeField] private float duration = 2f;
        [SerializeField] private FarmMotion[] motions = Array.Empty<FarmMotion>();
        [Tooltip("Objects hidden once the mechanism is fully open, for example a load that has been tipped out.")]
        [SerializeField] private GameObject[] hideWhenOpen = Array.Empty<GameObject>();

        private float _progress;
        private bool _ready;

        public string Label => label;
        public float Duration => duration;
        public bool IsOpen { get; private set; }

        public void Toggle() => IsOpen = !IsOpen;

        private void Awake() => Prepare();

        private void Update()
        {
            var target = IsOpen ? 1f : 0f;
            if (Mathf.Approximately(_progress, target)) return;
            _progress = Mathf.MoveTowards(_progress, target, Time.deltaTime / Mathf.Max(duration, 0.01f));
            Pose(_progress);
            if (_progress >= 1f)
                foreach (var item in hideWhenOpen) item.SetActive(false);
        }

        /// <summary>Puts every motion at the given progress: 0 = rest, 1 = open.</summary>
        public void Pose(float progress)
        {
            Prepare();
            foreach (var motion in motions)
            {
                var t = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(motion.delay, 1f, progress));
                motion.part.localRotation = Quaternion.AngleAxis(motion.angle * t, motion.axis) * motion.RestRotation;
                motion.part.localPosition = motion.RestPosition + motion.shift * t + motion.arc * Mathf.Sin(t * Mathf.PI);
            }
        }

        private void Prepare()
        {
            if (_ready) return;
            foreach (var motion in motions)
            {
                motion.RestRotation = motion.part.localRotation;
                motion.RestPosition = motion.part.localPosition;
            }
            _ready = true;
        }
    }
}
