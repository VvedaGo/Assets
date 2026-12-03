using System;
using UnityEngine;

namespace FarmMachinery
{
    /// <summary>
    /// Rear three-point linkage: raises and lowers the lower links and keeps the lift struts and the top link pointed at
    /// their moving ends.
    /// </summary>
    public sealed class FarmLinkage : MonoBehaviour
    {
        [SerializeField] private Transform lowerLinks;
        [SerializeField] private Transform linkPoint;
        [SerializeField] private float raisedAngle = 24f;
        [SerializeField] private float degreesPerSecond = 22f;
        [SerializeField] private FarmStrut[] struts = Array.Empty<FarmStrut>();
        [SerializeField] private Transform topLink;
        [Tooltip("Free end of the top link in the tractor's local space, lowered pose.")]
        [SerializeField] private Vector3 topLinkEnd;

        private Quaternion _linksRest, _topRest;
        private Vector3 _linkPointRest, _topDirection;
        private float _angle;
        private bool _ready;

        public bool Raised { get; private set; }
        public bool FullyRaised => _angle >= raisedAngle - 0.1f;
        public float RaisedAngle => raisedAngle;
        public Transform LinkPoint => linkPoint;

        public void Toggle() => Raised = !Raised;
        public void Lower() => Raised = false;

        private void Awake() => Prepare();

        public void Tick(float deltaTime) => Pose(Mathf.MoveTowards(_angle, Raised ? raisedAngle : 0f, degreesPerSecond * deltaTime));

        /// <summary>Sets the lift angle of the lower links in degrees (0 = lowered).</summary>
        public void Pose(float angle)
        {
            Prepare();
            _angle = angle;
            lowerLinks.localRotation = _linksRest * Quaternion.AngleAxis(_angle, Vector3.right);
            foreach (var strut in struts) strut.Aim(transform);
            if (topLink == null) return;
            var end = topLinkEnd + transform.InverseTransformPoint(linkPoint.position) - _linkPointRest;
            var direction = end - transform.InverseTransformPoint(topLink.position);
            topLink.rotation = transform.rotation * Quaternion.FromToRotation(_topDirection, direction) * _topRest;
        }

        private void Prepare()
        {
            if (_ready) return;
            _linksRest = lowerLinks.localRotation;
            _linkPointRest = transform.InverseTransformPoint(linkPoint.position);
            foreach (var strut in struts) strut.Prepare(transform);
            if (topLink != null)
            {
                _topDirection = topLinkEnd - transform.InverseTransformPoint(topLink.position);
                _topRest = Quaternion.Inverse(transform.rotation) * topLink.rotation;
            }
            _ready = true;
        }
    }
}
