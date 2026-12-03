using System;
using UnityEngine;

namespace FarmMachinery
{
    /// <summary>
    /// Rear three-point linkage: raises and lowers the lower links and keeps the telescopic lift struts and the top link
    /// pointed at their moving ends.
    /// </summary>
    public sealed class FarmLinkage : MonoBehaviour
    {
        [Serializable]
        public sealed class Strut
        {
            public Transform cylinder;
            public Transform rod;

            [NonSerialized] public Vector3 RestDirection;
            [NonSerialized] public Quaternion CylinderRest, RodRest;
        }

        [SerializeField] private Transform lowerLinks;
        [SerializeField] private Transform linkPoint;
        [SerializeField] private float raisedAngle = 24f;
        [SerializeField] private float degreesPerSecond = 22f;
        [SerializeField] private Strut[] struts = Array.Empty<Strut>();
        [SerializeField] private Transform topLink;
        [Tooltip("Free end of the top link in the tractor's local space, lowered pose.")]
        [SerializeField] private Vector3 topLinkEnd;

        private Quaternion _linksRest, _topRest;
        private Vector3 _linkPointRest, _topDirection;
        private float _angle;

        public bool Raised { get; private set; }
        public Transform LinkPoint => linkPoint;

        public void Toggle() => Raised = !Raised;
        public void Lower() => Raised = false;

        private void Awake()
        {
            _linksRest = lowerLinks.localRotation;
            _linkPointRest = transform.InverseTransformPoint(linkPoint.position);
            foreach (var strut in struts)
            {
                strut.RestDirection = transform.InverseTransformDirection(strut.rod.position - strut.cylinder.position);
                strut.CylinderRest = Quaternion.Inverse(transform.rotation) * strut.cylinder.rotation;
                strut.RodRest = Quaternion.Inverse(transform.rotation) * strut.rod.rotation;
            }
            if (topLink == null) return;
            _topDirection = topLinkEnd - transform.InverseTransformPoint(topLink.position);
            _topRest = Quaternion.Inverse(transform.rotation) * topLink.rotation;
        }

        public void Tick(float deltaTime)
        {
            _angle = Mathf.MoveTowards(_angle, Raised ? raisedAngle : 0f, degreesPerSecond * deltaTime);
            lowerLinks.localRotation = _linksRest * Quaternion.AngleAxis(_angle, Vector3.right);

            foreach (var strut in struts)
            {
                var now = transform.InverseTransformDirection(strut.rod.position - strut.cylinder.position);
                var turn = transform.rotation * Quaternion.FromToRotation(strut.RestDirection, now);
                strut.cylinder.rotation = turn * strut.CylinderRest;
                strut.rod.rotation = turn * strut.RodRest;
            }

            if (topLink == null) return;
            var end = topLinkEnd + transform.InverseTransformPoint(linkPoint.position) - _linkPointRest;
            var direction = end - transform.InverseTransformPoint(topLink.position);
            topLink.rotation = transform.rotation * Quaternion.FromToRotation(_topDirection, direction) * _topRest;
        }
    }
}
