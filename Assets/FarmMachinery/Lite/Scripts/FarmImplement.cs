using System;
using System.Collections.Generic;
using UnityEngine;

namespace FarmMachinery
{
    public enum FarmMount
    {
        /// <summary>Carried on the three-point linkage (point Link3P_Front).</summary>
        Linkage,
        /// <summary>Towed on a drawbar eye (point Hitch_Front).</summary>
        Drawbar,
    }

    /// <summary>An implement or trailer that a tractor can pick up. It is moved by <see cref="FarmHitch"/>.</summary>
    public sealed class FarmImplement : MonoBehaviour
    {
        private const float CoupleSeconds = 0.35f;
        private const float MaxTrailerAngle = 70f;

        private static readonly List<FarmImplement> Active = new List<FarmImplement>();

        [SerializeField] private string displayName = "Implement";
        [SerializeField] private FarmMount mount;
        [SerializeField] private Transform frontPoint;
        [Tooltip("Drawbar fork at the back, for towing a second trailer. Optional.")]
        [SerializeField] private Transform rearHitch;
        [Tooltip("Local Z of the axle (or axle group) the trailer pivots on while towed.")]
        [SerializeField] private float axleZ;
        [SerializeField] private FarmWheel[] wheels = Array.Empty<FarmWheel>();
        [SerializeField] private FarmMechanism mechanism;

        private Vector3 _fromPosition;
        private Quaternion _fromRotation;
        private float _blend = 1f;
        private float _groundHeight;

        public static IReadOnlyList<FarmImplement> All => Active;

        public string DisplayName => displayName;
        public FarmMount Mount => mount;
        public Transform FrontPoint => frontPoint;
        public Transform RearHitch => rearHitch;
        public FarmMechanism Mechanism => mechanism;
        public FarmHitch Owner { get; private set; }
        /// <summary>The trailer towed behind this one.</summary>
        public FarmImplement Next { get; set; }

        private void OnEnable() => Active.Add(this);
        private void OnDisable() => Active.Remove(this);

        public void Attach(FarmHitch owner)
        {
            Owner = owner;
            _groundHeight = transform.position.y;
            _fromPosition = transform.position;
            _fromRotation = transform.rotation;
            _blend = 0f;
        }

        public void Detach()
        {
            Owner = null;
            var position = transform.position;
            position.y = _groundHeight;
            transform.SetPositionAndRotation(position, Quaternion.Euler(0f, transform.eulerAngles.y, 0f));
        }

        /// <summary>Hang on the linkage: the front point sits on the link point, the implement stays level.</summary>
        public void FollowLinkage(Transform linkPoint, Quaternion heading, float deltaTime)
        {
            var before = transform.position;
            var local = transform.InverseTransformPoint(frontPoint.position);
            Apply(linkPoint.position - heading * local, heading, deltaTime);
            var lifted = transform.position.y - _groundHeight > 0.03f;
            if (!lifted) Roll(Vector3.Dot(transform.position - before, transform.forward));
        }

        /// <summary>Tow on a drawbar: the eye stays on the fork, the axle trails behind it.</summary>
        public void FollowDrawbar(Transform fork, float deltaTime)
        {
            var eye = transform.InverseTransformPoint(frontPoint.position);
            var axle = transform.TransformPoint(new Vector3(0f, 0f, axleZ));
            var direction = Vector3.ProjectOnPlane(fork.position - axle, Vector3.up);
            var heading = direction.sqrMagnitude > 1e-6f ? Quaternion.LookRotation(direction) : transform.rotation;
            var pullerYaw = fork.eulerAngles.y;
            var relative = Mathf.Clamp(Mathf.DeltaAngle(pullerYaw, heading.eulerAngles.y), -MaxTrailerAngle, MaxTrailerAngle);
            heading = Quaternion.Euler(0f, pullerYaw + relative, 0f);
            var target = fork.position - heading * eye;
            target.y = _groundHeight;
            Apply(target, heading, deltaTime);
            Roll(Vector3.Dot(transform.TransformPoint(new Vector3(0f, 0f, axleZ)) - axle, transform.forward));
        }

        private void Apply(Vector3 position, Quaternion rotation, float deltaTime)
        {
            if (_blend < 1f)
            {
                _blend = Mathf.Min(1f, _blend + deltaTime / CoupleSeconds);
                var t = Mathf.SmoothStep(0f, 1f, _blend);
                position = Vector3.Lerp(_fromPosition, position, t);
                rotation = Quaternion.Slerp(_fromRotation, rotation, t);
            }
            transform.SetPositionAndRotation(position, rotation);
        }

        private void Roll(float distance)
        {
            foreach (var wheel in wheels) wheel.Roll(distance);
        }
    }
}
