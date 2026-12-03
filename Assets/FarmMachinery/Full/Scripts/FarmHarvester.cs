using System;
using UnityEngine;

namespace FarmMachinery
{
    /// <summary>
    /// A drivable harvester without rigidbody physics: rear-wheel steering, rolling wheels, a lifting feeder that carries a
    /// detachable header, working organs, and a box test that stops it in front of other colliders. Drive it with
    /// <see cref="Tick"/>.
    /// </summary>
    public sealed class FarmHarvester : MonoBehaviour
    {
        [SerializeField] private string displayName = "Harvester";

        [Header("Wheels")]
        [SerializeField] private FarmWheel[] wheels = Array.Empty<FarmWheel>();
        [Tooltip("Rear wheel carriers; they turn opposite to the steering input.")]
        [SerializeField] private Transform[] steerPivots = Array.Empty<Transform>();
        [SerializeField] private float frontAxleZ = 1.2f;
        [SerializeField] private float rearAxleZ = -3f;

        [Header("Cab")]
        [SerializeField] private Transform steeringWheel;
        [SerializeField] private Vector3 steeringWheelAxis = Vector3.up;
        [SerializeField] private Transform beacon;
        [SerializeField] private Transform seat;
        [SerializeField] private FarmMechanism door;

        [Header("Feeder and header")]
        [SerializeField] private Transform feeder;
        [SerializeField] private Transform feederPoint;
        [SerializeField] private float raisedAngle = -6f;
        [SerializeField] private float reach = 1.8f;

        [Header("Work")]
        [SerializeField] private FarmWorkingParts working;
        [Tooltip("Unloading auger or silage spout.")]
        [SerializeField] private FarmMechanism unload;
        [Tooltip("Tank covers and service panels.")]
        [SerializeField] private FarmMechanism service;

        [Header("Driving")]
        [SerializeField] private float maxForwardSpeed = 4.5f;
        [SerializeField] private float maxReverseSpeed = 2f;
        [SerializeField] private float acceleration = 2f;
        [SerializeField] private float braking = 7f;
        [SerializeField] private float maxSteerAngle = 28f;
        [SerializeField] private float steerSpeed = 60f;
        [Tooltip("Main box of the machine; every box on the same object takes part in the blocking test.")]
        [SerializeField] private BoxCollider hull;

        private static readonly Collider[] Hits = new Collider[32];

        private Quaternion[] _steerRest;
        private Quaternion _steeringRest, _beaconRest, _feederRest;
        private float _speed, _steer, _beaconAngle, _lift;
        private Bounds _footprint;

        public string DisplayName => displayName;
        public float Speed => _speed;
        public Transform Seat => seat;
        public FarmMechanism Door => door;
        public FarmMechanism Unload => unload;
        public FarmMechanism Service => service;
        public FarmHeader Header { get; private set; }
        public bool Raised { get; private set; }
        public bool Working { get; private set; }
        public Transform FeederPoint => feederPoint;

        private void Awake()
        {
            _steerRest = Array.ConvertAll(steerPivots, pivot => pivot.localRotation);
            if (steeringWheel != null) _steeringRest = steeringWheel.localRotation;
            if (beacon != null) _beaconRest = beacon.localRotation;
            _feederRest = feeder.localRotation;
            if (hull == null) return;
            _footprint = new Bounds(hull.center, hull.size);
            foreach (var box in hull.GetComponents<BoxCollider>()) _footprint.Encapsulate(new Bounds(box.center, box.size));
        }

        public void ToggleLift() => Raised = !Raised;

        public void ToggleWork()
        {
            Working = !Working;
            if (working != null) working.Running = Working;
            if (Header != null && Header.Working != null) Header.Working.Running = Working;
        }

        /// <summary>The free header whose feeder point is closest to the feeder, within reach.</summary>
        public FarmHeader FindHeader()
        {
            if (Header != null) return null;
            FarmHeader best = null;
            var bestDistance = reach;
            foreach (var header in FarmHeader.All)
            {
                if (header.Owner != null) continue;
                var distance = Vector3.ProjectOnPlane(header.FeederPoint.position - feederPoint.position, Vector3.up).magnitude;
                if (distance >= bestDistance) continue;
                best = header;
                bestDistance = distance;
            }
            return best;
        }

        public void ToggleHeader()
        {
            if (Header != null)
            {
                Header.Detach();
                Header = null;
                return;
            }
            var candidate = FindHeader();
            if (candidate == null) return;
            Header = candidate;
            Header.Attach(this);
            if (Header.Working != null) Header.Working.Running = Working;
        }

        public void Tick(FarmDriveInput input, bool engineOn, float deltaTime)
        {
            UpdateSpeed(input, deltaTime);
            _steer = Mathf.MoveTowards(_steer, Mathf.Clamp(input.Steer, -1f, 1f) * maxSteerAngle, steerSpeed * deltaTime);
            var travelled = Move(deltaTime);
            for (var i = 0; i < steerPivots.Length; i++)
                steerPivots[i].localRotation = _steerRest[i] * Quaternion.AngleAxis(-_steer, Vector3.up);
            if (!Mathf.Approximately(travelled, 0f))
                foreach (var wheel in wheels) wheel.Roll(travelled);
            if (steeringWheel != null)
                steeringWheel.localRotation = _steeringRest * Quaternion.AngleAxis(_steer * 4f, steeringWheelAxis);
            if (beacon != null)
            {
                if (engineOn) _beaconAngle = Mathf.Repeat(_beaconAngle + 300f * deltaTime, 360f);
                beacon.localRotation = _beaconRest * Quaternion.AngleAxis(_beaconAngle, Vector3.up);
            }
            _lift = Mathf.MoveTowards(_lift, Raised ? raisedAngle : 0f, 5f * deltaTime);
            feeder.localRotation = _feederRest * Quaternion.AngleAxis(_lift, Vector3.right);
            if (Header != null) Header.Follow(feederPoint);
        }

        private void UpdateSpeed(FarmDriveInput input, float deltaTime)
        {
            var throttle = Mathf.Clamp(input.Throttle, -1f, 1f);
            var target = input.Brake ? 0f : throttle * (throttle >= 0f ? maxForwardSpeed : maxReverseSpeed);
            var slowing = input.Brake || Mathf.Abs(target) < Mathf.Abs(_speed) || target * _speed < 0f;
            _speed = Mathf.MoveTowards(_speed, target, (slowing ? braking : acceleration) * deltaTime);
        }

        /// <summary>Bicycle model with the steered axle at the back: the machine turns about the line of the front axle.</summary>
        private float Move(float deltaTime)
        {
            var distance = _speed * deltaTime;
            if (Mathf.Approximately(distance, 0f)) return 0f;
            var wheelbase = frontAxleZ - rearAxleZ;
            var yaw = distance / wheelbase * Mathf.Tan(_steer * Mathf.Deg2Rad) * Mathf.Rad2Deg;
            var rotation = Quaternion.Euler(0f, transform.eulerAngles.y + yaw, 0f);
            var axle = transform.TransformPoint(new Vector3(0f, 0f, frontAxleZ));
            axle += Quaternion.Euler(0f, transform.eulerAngles.y + yaw * 0.5f, 0f) * Vector3.forward * distance;
            var position = axle - rotation * new Vector3(0f, 0f, frontAxleZ);
            position.y = transform.position.y;
            if (Blocked(position, rotation))
            {
                _speed = 0f;
                return 0f;
            }
            transform.SetPositionAndRotation(position, rotation);
            return distance;
        }

        private bool Blocked(Vector3 position, Quaternion rotation)
        {
            if (hull == null) return false;
            // the whole footprint, without the lowest 0.4 m so that the ground and flat field modules never block
            var size = _footprint.size;
            var half = new Vector3(size.x * 0.46f, Mathf.Max(0.1f, (size.y - 0.4f) * 0.5f), size.z * 0.48f);
            var next = position + rotation * _footprint.center;
            var now = transform.position + transform.rotation * _footprint.center;
            var count = Physics.OverlapBoxNonAlloc(next + Vector3.up * 0.2f, half, Hits, rotation, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            for (var i = 0; i < count; i++)
            {
                var other = Hits[i];
                if (other.transform.IsChildOf(transform)) continue;
                if (Header != null && other.transform.IsChildOf(Header.transform)) continue;
                if (other.GetComponentInParent<FarmHeader>() != null) continue;     // headers are approached to be picked up
                if (Vector3.Distance(other.ClosestPoint(next), next) < Vector3.Distance(other.ClosestPoint(now), now)) return true;
            }
            return false;
        }
    }
}
