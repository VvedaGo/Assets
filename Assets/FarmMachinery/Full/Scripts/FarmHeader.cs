using System.Collections.Generic;
using UnityEngine;

namespace FarmMachinery
{
    /// <summary>A header that a harvester can pick up by its feeder interface (point Feeder_Rear).</summary>
    public sealed class FarmHeader : MonoBehaviour
    {
        private static readonly List<FarmHeader> Active = new List<FarmHeader>();

        [SerializeField] private string displayName = "Header";
        [SerializeField] private Transform feederPoint;
        [SerializeField] private FarmWorkingParts working;
        [SerializeField] private FarmMechanism mechanism;

        private float _groundHeight;

        public static IReadOnlyList<FarmHeader> All => Active;

        public string DisplayName => displayName;
        public Transform FeederPoint => feederPoint;
        public FarmWorkingParts Working => working;
        public FarmMechanism Mechanism => mechanism;
        public FarmHarvester Owner { get; private set; }

        private void OnEnable() => Active.Add(this);
        private void OnDisable() => Active.Remove(this);

        public void Attach(FarmHarvester owner)
        {
            _groundHeight = transform.position.y;
            Owner = owner;
        }

        public void Detach()
        {
            Owner = null;
            if (working != null) working.Running = false;
            var position = transform.position;
            position.y = _groundHeight;
            transform.SetPositionAndRotation(position, Quaternion.Euler(0f, transform.eulerAngles.y, 0f));
        }

        /// <summary>Puts the header so that its feeder point coincides with the harvester's.</summary>
        public void Follow(Transform feederFront)
        {
            var local = Quaternion.Inverse(transform.rotation) * feederPoint.rotation;
            var offset = transform.InverseTransformPoint(feederPoint.position);
            var rotation = feederFront.rotation * Quaternion.Inverse(local);
            transform.SetPositionAndRotation(feederFront.position - rotation * offset, rotation);
        }
    }
}
