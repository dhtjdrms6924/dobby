cmake_minimum_required(VERSION 3.8)
project(vehicle_navigation)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)

# 1. Python 브릿지 스크립트 설치
install(PROGRAMS
  rasa_bridge.py
  hardware_bridge.py
  DESTINATION lib/${PROJECT_NAME}
)

# 2. 런치 및 맵 폴더 설치
install(DIRECTORY
  launch
  maps
  DESTINATION share/${PROJECT_NAME}
)

if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  set(ament_cmake_copyright_FOUND TRUE)
  set(ament_cmake_cpplint_FOUND TRUE)
  ament_lint_auto_find_test_dependencies()
endif()

ament_package()