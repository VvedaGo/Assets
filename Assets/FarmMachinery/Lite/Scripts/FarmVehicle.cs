using System;
using UnityEngine;

namespace FarmMachinery
{
    public struct FarmDriveInput
    {
        public float Throttle;
        public float Steer;
        public bool Brake;
    }

    /// <summary>
    /// A drivable tractor without rigidbody physics: bicycle-model steering, rolling wheels, turning front wheels and steering
    /// wheel, spinning beacon, and a box test that stops it in front of other colliders. Drive it by calling <see cref="Tick"/>.
    /// </summary>
    public sealed class FarmVehicle : MonoBehaviour
    {
        [SerializeField] private string displayName = "Tractor";

        [Header("Wheels")]
        [SerializeField] private FarmWheel[] wheels = Array.Empty<FarmWheel>();
        [Tooltip("Parts that yaw with the steering (front wheel carriers).")]
        [SerializeField] private Transform[] steerPivots = Array.Empty<Transform>();
        [Tooltip("Steering rams of an articulated frame. Optional.")]
        [SerializeField] private FarmStrut[] steerStruts = Array.Empty<FarmStrut>();
        [SerializeField] private float frontAxleZ = 1.35f;
        [SerializeField] private float rearAxleZ = -1f;

        [Header("Cab")]
        [SerializeField] private Transform steeringWheel;
        [SerializeField] private Vector3 steeringWheelAxis = Vector3.up;
        [SerializeField] private float steeringWheelRatio = 4f;
        [SerializeField] private Transform beacon;
        [SerializeField] private FarmMechanism door;
        [SerializeField] private Transform seat;

        [Header("Driving")]
        [SerializeField] private float maxForwardSpeed = 6f;
        [SerializeField] private float maxReverseSpeed = 2.5f;
        [SerializeField] private float acceleration = 3f;
        [SerializeField] private float braking = 9f;
        [SerializeField] private float maxSteerAngle = 30f;
        [SerializeField] private float steerSpeed = 70f;

        [Header("Parts")]
        [SerializeField] private FarmLinkage linkage;
        [SerializeField] private FarmHitch hitch;
        [Tooltip("Box tested against other colliders while driving, in the tractor's local space.")]
        [SerializeField] private Bounds hull;

        private static readonly Collider[] Hits = new Collider[32];

        private Quaternion[] _steerRest;
        private Quaternion _steeringRest, _beaconRest;
        private float _speed, _steer, _beaconAngle;

        public string DisplayName => displayName;
        public float Speed => _speed;
        public Transform Seat => seat;
        public FarmLinkage Linkage => linkage;
        public FarmHitch Hitch => hitch;
        public FarmMechanism Door => door;

        private void Awake()
        {
            _steerRest = Array.ConvertAll(steerPivots, pivot => pivot.localRotation);
            if (steeringWheel != null) _steeringRest = steeringWheel.localRotation;
            if (beacon != null) _beaconRest = beacon.localRotation;
            foreach (var strut in steerStruts) strut.Prepare(transform);
        }

        public void Tick(FarmDriveInput input, bool engineOn, float deltaTime)
        {
            UpdateSpeed(input, deltaTime);
            _steer = Mathf.MoveTowards(_steer, Mathf.Clamp(input.Steer, -1f, 1f) * maxSteerAngle, steerSpeed * deltaTime);
            var travelled = Move(deltaTime);
            Animate(travelled, engineOn, deltaTime);
            linkage.Tick(deltaTime);
            hitch.Follow(deltaTime);
        }

        private void UpdateSpeed(FarmDriveInput input, float deltaTime)
        {
            var throttle = Mathf.Clamp(input.Throttle, -1f, 1f);
            var target = input.Brake ? 0f : throttle * (throttle >= 0f ? maxForwardSpeed : maxReverseSpeed);
            var slowing = input.Brake || Mathf.Abs(target) < Mathf.Abs(_speed) || target * _speed < 0f;
            _speed = Mathf.MoveTowards(_speed, target, (slowing ? braking : acceleration) * deltaTime);
        }

        /// <summary>Bicycle model around the rear axle. Returns the distance travelled (negative in reverse).</summary>
        private float Move(float deltaTime)
        {
            var distance = _speed * deltaTime;
            if (Mathf.Approximately(distance, 0f)) return 0f;
            var wheelbase = frontAxleZ - rearAxleZ;
            var yaw = distance / wheelbase * Mathf.Tan(_steer * Mathf.Deg2Rad) * Mathf.Rad2Deg;
            var rotation = Quaternion.Euler(0f, transform.eulerAngles.y + yaw, 0f);
            var rearAxle = transform.TransformPoint(new Vector3(0f, 0f, rearAxleZ));
            var heading = Quaternion.Euler(0f, transform.eulerAngles.y + yaw * 0.5f, 0f);
            rearAxle += heading * Vector3.forward * distance;
            var position = rearAxle - rotation * new Vector3(0f, 0f, rearAxleZ);
            position.y = transform.position.y;
            if (Blocked(position, rotation))
            {
                _speed = 0f;
                return 0f;
            }
            transform.SetPositionAndRotation(position, rotation);
            return distance;
        }

        /// <summary>True when the pose would push the tractor further into another collider (backing out stays possible).</summary>
        private bool Blocked(Vector3 position, Quaternion rotation)
        {
            if (hull.size == Vector3.zero) return false;
            var count = Overlap(position, rotation);
            for (var i = 0; i < count; i++)
            {
                var other = Hits[i];
                if (Ignored(other)) continue;
                var here = other.ClosestPoint(HullCenter(transform.position, transform.rotation));
                var there = other.ClosestPoint(HullCenter(position, rotation));
                if (Vector3.Distance(there, HullCenter(position, rotation)) < Vector3.Distance(here, HullCenter(transform.position, transform.rotation)))
                    return true;
            }
            return false;
        }

        private Vector3 HullCenter(Vector3 position, Quaternion rotation) => position + rotation * hull.center;

        private int Overlap(Vector3 position, Quaternion rotation)
        {
            // the lowest 0.4 m is left out so the ground and flat field modules never block
            var size = hull.size;
            var half = new Vector3(size.x * 0.48f, (size.y - 0.4f) * 0.5f, size.z * 0.48f);
            var center = HullCenter(position, rotation) + Vector3.up * 0.2f;
            return Physics.OverlapBoxNonAlloc(center, half, Hits, rotation, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
        }

        private bool Ignored(Collider other)
        {
            if (other.transform.IsChildOf(transform)) return true;
            foreach (var implement in hitch.Attached)
                if (other.transform.IsChildOf(implement.transform)) return true;
            return false;
        }

        private void Animate(float travelled, bool engineOn, float deltaTime)
        {
            for (var i = 0; i < steerPivots.Length; i++)
                steerPivots[i].localRotation = _steerRest[i] * Quaternion.AngleAxis(_steer, Vector3.up);
            foreach (var strut in steerStruts) strut.Aim(transform);
            if (!Mathf.Approximately(travelled, 0f))
                foreach (var wheel in wheels) wheel.Roll(travelled);
            if (steeringWheel != null)
                steeringWheel.localRotation = _steeringRest * Quaternion.AngleAxis(_steer * steeringWheelRatio, steeringWheelAxis);
            if (beacon == null) return;
            if (engineOn) _beaconAngle = Mathf.Repeat(_beaconAngle + 300f * deltaTime, 360f);
            beacon.localRotation = _beaconRest * Quaternion.AngleAxis(_beaconAngle, Vector3.up);
        }
    }
}
