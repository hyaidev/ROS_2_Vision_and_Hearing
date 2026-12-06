from setuptools import setup

package_name = 'aisd_hearing'
setup(name=package_name, version="0.0.0", packages=[package_name],
      data_files=[("share/ament_index/resource_index/packages", ["resource/" + package_name]),
                  ("share/" + package_name, ['package.xml', 'unr_deepspeech_LICENSE'])],
      install_requires=["setuptools"], zip_safe=True,
      maintainer="Student", maintainer_email="student@example.com",
      description="ROS 2 hearing and speaking assignment", license="TODO: No license",
      entry_points={"console_scripts": ['recording_publisher = aisd_hearing.recording_publisher:main', 'words_publisher = aisd_hearing.words_publisher:main', 'speak_client = aisd_hearing.speak_client:main', 'ollama_node = aisd_hearing.ollama_node:main']})
