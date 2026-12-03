using System;
using UnityEngine;

namespace FarmMachinery
{
    /// <summary>A part that turns continuously about a local axis while the machine works.</summary>
    [Serializable]
    public sealed class FarmRotor
    {
        public Transform part;
        public Vector3 axis = Vector3.right;
        public float degreesPerSecond = 180f;

        [NonSerialized] public Quaternion Rest;
        [NonSerialized] public float Angle;
    }

    /// <summary>A part that slides to and fro while the machine works, for example a sickle knife.</summary>
    [Serializable]
    public sealed class FarmSlider
    {
        public Transform part;
        public Vector3 travel = Vector3.right * 0.04f;
        public float cyclesPerSecond = 3f;

        [NonSerialized] public Vector3 Rest;
        [NonSerialized] public float Phase;
    }

    /// <summary>
    /// The working organs of a machine: rotors and sliders. They run while <see cref="Running"/> is true, or, with
    /// <c>runWhenMoving</c>, while the machine is being pulled along.
    /// </summary>
    public sealed class FarmWorkingParts : MonoBehaviour
    {
        [SerializeField] private FarmRotor[] rotors = Array.Empty<FarmRotor>();
        [SerializeField] private FarmSlider[] sliders = Array.Empty<FarmSlider>();
        [SerializeField] private bool running;
        [SerializeField] private bool runWhenMoving;

        private Vector3 _last;

        public bool Running
        {
            get => running;
            set => running = value;
        }

        public void Toggle() => running = !running;

        private void Awake()
        {
            foreach (var rotor in rotors) rotor.Rest = rotor.part.localRotation;
            foreach (var slider in sliders) slider.Rest = slider.part.localPosition;
            _last = transform.position;
        }

        private void Update()
        {
            var moved = (transform.position - _last).sqrMagnitude > 1e-7f;
            _last = transform.position;
            if (!running && !(runWhenMoving && moved)) return;
            foreach (var rotor in rotors)
            {
                rotor.Angle = Mathf.Repeat(rotor.Angle + rotor.degreesPerSecond * Time.deltaTime, 360f);
                rotor.part.localRotation = rotor.Rest * Quaternion.AngleAxis(rotor.Angle, rotor.axis);
            }
            foreach (var slider in sliders)
            {
                slider.Phase = Mathf.Repeat(slider.Phase + slider.cyclesPerSecond * Time.deltaTime, 1f);
                slider.part.localPosition = slider.Rest + slider.travel * Mathf.Sin(slider.Phase * Mathf.PI * 2f);
            }
        }
    }
}
