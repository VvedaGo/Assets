using System;
using UnityEngine;

namespace FarmMachinery
{
    /// <summary>A two-piece hydraulic strut: cylinder and rod keep pointing at each other's pivot.</summary>
    [Serializable]
    public sealed class FarmStrut
    {
        public Transform cylinder;
        public Transform rod;

        [NonSerialized] private Vector3 _restDirection;
        [NonSerialized] private Quaternion _cylinderRest, _rodRest;
        [NonSerialized] private bool _ready;

        public void Prepare(Transform root)
        {
            if (_ready) return;
            _restDirection = root.InverseTransformDirection(rod.position - cylinder.position);
            _cylinderRest = Quaternion.Inverse(root.rotation) * cylinder.rotation;
            _rodRest = Quaternion.Inverse(root.rotation) * rod.rotation;
            _ready = true;
        }

        public void Aim(Transform root)
        {
            var now = root.InverseTransformDirection(rod.position - cylinder.position);
            var turn = root.rotation * Quaternion.FromToRotation(_restDirection, now);
            cylinder.rotation = turn * _cylinderRest;
            rod.rotation = turn * _rodRest;
        }
    }
}
