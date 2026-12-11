#pragma once

#include <functional>
#include <string>

#include <wayfire/config/types.hpp>
#include <wayfire/option-wrapper.hpp>

namespace vyrn::decor
{
struct option_values_t
{
    int radius;
    double corner_power;
    int border_width;
    wf::color_t active_color;
    wf::color_t inactive_color;
    bool shadow_enabled;
    int shadow_radius;
    int shadow_spread;
    int shadow_offset_x;
    int shadow_offset_y;
    wf::color_t shadow_color;

    bool has_effect() const;
};

class option_state_t
{
  public:
    option_state_t();

    option_values_t values() const;
    void set_callback(std::function<void()> callback);

  private:
    wf::option_wrapper_t<int> radius{"vyrn-decor/radius"};
    wf::option_wrapper_t<double> corner_power{"vyrn-decor/corner_power"};
    wf::option_wrapper_t<int> border_width{"vyrn-decor/border_width"};
    wf::option_wrapper_t<wf::color_t> active_color{"vyrn-decor/active_color"};
    wf::option_wrapper_t<wf::color_t> inactive_color{"vyrn-decor/inactive_color"};
    wf::option_wrapper_t<bool> shadow_enabled{"vyrn-decor/shadow_enabled"};
    wf::option_wrapper_t<int> shadow_radius{"vyrn-decor/shadow_radius"};
    wf::option_wrapper_t<int> shadow_spread{"vyrn-decor/shadow_spread"};
    wf::option_wrapper_t<int> shadow_offset_x{"vyrn-decor/shadow_offset_x"};
    wf::option_wrapper_t<int> shadow_offset_y{"vyrn-decor/shadow_offset_y"};
    wf::option_wrapper_t<wf::color_t> shadow_color{"vyrn-decor/shadow_color"};
    wf::option_wrapper_t<std::string> ignore_views{"vyrn-decor/ignore_views"};
};
}
